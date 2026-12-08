"""Integration layer: the LLM and the three agent tools.

Each tool wraps one independently working module:
    predict_churn              -> ml/predict.py                (Random Forest pipeline)
    search_retention_policies  -> chromadb_module/vector_service.py (semantic search)
    query_customer_graph       -> neo4j_module/graph_service.py     (Cypher queries)

Every tool returns a JSON string {"status": ..., ...} and never raises, so a
failing database or a bad argument becomes a structured error the LLM can
read and react to (ask the user, try another tool, or explain the problem).
"""
import json
import os
import sys
from pathlib import Path
from typing import Literal, Optional

from dotenv import load_dotenv
from langchain_core.tools import tool

ROOT = Path(__file__).resolve().parents[2]  # repository root
for folder in ("ml", "chromadb_module", "neo4j_module"):
    path = str(ROOT / folder)
    if path not in sys.path:
        sys.path.append(path)

load_dotenv(ROOT / ".env")


def _ok(tool_name, data):
    return json.dumps({"status": "ok", "tool": tool_name, "data": data}, default=str)


def _error(tool_name, error):
    return json.dumps({"status": "error", "tool": tool_name, "error": str(error)})


def _compact_offers(data):
    """Keep tool results small: the free Groq tier allows only ~8,000 tokens
    per minute, and every tool result is sent back to the LLM in every later
    iteration. For offers the customer is NOT eligible for, the LLM only needs
    the name and the reason, not the full description."""
    data = dict(data)
    data["not_eligible_offers"] = [
        {"offer": o["offer"],
         "conditions_not_met": o.get("conditions_not_met", []),
         "unknown_conditions": o.get("unknown_conditions", [])}
        for o in data.get("not_eligible_offers", [])
    ]
    return data


# --------------------------------------------------------------------------
# Tool 1: Machine learning
# --------------------------------------------------------------------------
@tool
def predict_churn(
    age: Optional[int] = None,
    gender: Optional[str] = None,
    tenure: Optional[int] = None,
    usage_frequency: Optional[int] = None,
    support_calls: Optional[int] = None,
    payment_delay: Optional[int] = None,
    subscription_type: Optional[str] = None,
    contract_length: Optional[str] = None,
    total_spend: Optional[float] = None,
    last_interaction: Optional[int] = None,
) -> str:
    """Predict whether a customer is likely to churn (stop using the service).

    Needs all 10 features: age, gender (Male/Female), tenure (months),
    usage_frequency (uses per month), support_calls, payment_delay (days late),
    subscription_type (Basic/Standard/Premium), contract_length
    (Monthly/Quarterly/Annual), total_spend, last_interaction (days since last
    contact). Only pass values the user or another tool actually gave you.
    If something is missing the result has status "missing_input" and lists
    the missing fields: then ask the user for them. Returns churn
    probability, predicted label and risk level."""
    from predict import predict_churn as run_prediction

    features = dict(
        age=age, gender=gender, tenure=tenure, usage_frequency=usage_frequency,
        support_calls=support_calls, payment_delay=payment_delay,
        subscription_type=subscription_type, contract_length=contract_length,
        total_spend=total_spend, last_interaction=last_interaction,
    )
    try:
        result = run_prediction(features)
    except Exception as error:
        return _error("predict_churn", error)
    return json.dumps({"tool": "predict_churn", **result}, default=str)


# --------------------------------------------------------------------------
# Tool 2: Vector database (ChromaDB)
# --------------------------------------------------------------------------
RetentionTopic = Literal[
    "payment_delay", "support_calls", "low_usage", "contract", "tenure",
    "inactivity", "subscription", "high_value", "communication",
]


@tool
def search_retention_policies(
    query: str,
    topic: Optional[RetentionTopic] = None,
    top_k: int = 3,
) -> str:
    """Semantic search over the retention policy documents (service guidelines,
    recovery steps, offer descriptions, communication tone).

    Use it to find WHAT TO DO for a churn risk, e.g. "customer pays 20 days
    late", "how to write a win-back message". Optionally restrict to one
    topic. Returns the most relevant passages with their source file and a
    similarity score. Quote only what the passages say."""
    if not query or not query.strip():
        return _error("search_retention_policies", "query must not be empty")
    try:
        from vector_service import retention_search_tool, retention_topic_search_tool

        top_k = max(1, min(int(top_k), 8))
        hits = (retention_topic_search_tool(query, topic, top_k) if topic
                else retention_search_tool(query, top_k))
        return _ok("search_retention_policies", {"query": query, "topic": topic, "results": hits})
    except Exception as error:
        return _error("search_retention_policies", error)


# --------------------------------------------------------------------------
# Tool 3: Graph database (Neo4j)
# --------------------------------------------------------------------------
GraphQuery = Literal[
    "customer_profile", "offers_for_customer", "offers_for_profile",
    "plan_offers", "segments", "upgrade_paths",
    "subscription_churn_summary", "customers_by_churn", "graph_statistics",
]


@tool
def query_customer_graph(
    query_type: GraphQuery,
    customer_id: Optional[int] = None,
    subscription_type: Optional[str] = None,
    contract_length: Optional[str] = None,
    payment_delay: Optional[int] = None,
    support_calls: Optional[int] = None,
    usage_frequency: Optional[int] = None,
    tenure: Optional[int] = None,
    last_interaction: Optional[int] = None,
    total_spend: Optional[float] = None,
    churn: Optional[int] = None,
    limit: int = 10,
) -> str:
    """Query the Neo4j graph of customers, segments, service plans, offers and
    eligibility rules.

    query_type options:
    - customer_profile: stored facts of one customer (needs customer_id)
    - offers_for_customer: customer's segments + eligible/not eligible offers
      with the reasons (needs customer_id)
    - offers_for_profile: same eligibility check for a customer that is NOT in
      the database; pass the values you know (subscription_type,
      contract_length, payment_delay, support_calls, usage_frequency, tenure,
      last_interaction, total_spend)
    - plan_offers: offers available on a plan (needs subscription_type)
    - segments: all customer segments, their rules and offers
    - upgrade_paths: next plans/contracts (needs subscription_type and contract_length)
    - subscription_churn_summary: customer counts by plan and churn
    - customers_by_churn: example customers with churn 0 or 1 (needs churn)
    - graph_statistics: node counts"""
    name = "query_customer_graph"
    try:
        import graph_service as gs

        limit = max(1, min(int(limit), 50))
        if query_type in ("customer_profile", "offers_for_customer"):
            if customer_id is None:
                return _error(name, "customer_id is required for " + query_type)
            fn = gs.customer_profile_tool if query_type == "customer_profile" else gs.offers_for_customer_tool
            data = fn(int(customer_id))
            if data is None:
                return json.dumps({"status": "not_found", "tool": name,
                                   "error": f"Customer {customer_id} is not in the graph"})
            if query_type == "offers_for_customer":
                data = _compact_offers(data)
            return _ok(name, data)
        if query_type == "offers_for_profile":
            profile = {k: v for k, v in dict(
                subscription_type=subscription_type, contract_length=contract_length,
                payment_delay=payment_delay, support_calls=support_calls,
                usage_frequency=usage_frequency, tenure=tenure,
                last_interaction=last_interaction, total_spend=total_spend,
            ).items() if v is not None}
            if not profile:
                return _error(name, "offers_for_profile needs at least one customer value")
            return _ok(name, _compact_offers({"profile": profile, **gs.evaluate_offers(profile)}))
        if query_type == "plan_offers":
            return _ok(name, gs.plan_offers_tool(subscription_type))
        if query_type == "segments":
            return _ok(name, gs.segments_tool())
        if query_type == "upgrade_paths":
            return _ok(name, gs.upgrade_paths_tool(subscription_type, contract_length))
        if query_type == "subscription_churn_summary":
            return _ok(name, gs.subscription_churn_summary_tool())
        if query_type == "customers_by_churn":
            if churn not in (0, 1):
                return _error(name, "churn must be 0 or 1")
            return _ok(name, gs.churn_customers_tool(churn, limit))
        if query_type == "graph_statistics":
            return _ok(name, gs.graph_statistics_tool())
        return _error(name, f"Unknown query_type: {query_type}")
    except Exception as error:
        return _error(name, error)


# --------------------------------------------------------------------------
# LLM
# --------------------------------------------------------------------------
def _groq_model(name, max_retries):
    """One Groq chat model with the right options for its model family."""
    from langchain_groq import ChatGroq
    extra = {}
    if name.startswith("openai/gpt-oss"):
        # gpt-oss "thinks" before answering; "low" = shorter thinking,
        # fewer tokens and faster answers (enough for choosing tools).
        extra["reasoning_effort"] = "low"
    elif name.startswith("qwen/"):
        # Qwen writes its thinking inside <think> tags: hide it from the answer.
        extra["reasoning_format"] = "hidden"
    # max_retries: on a 429 "rate limit" answer the client waits the time
    # Groq asks for (if it is short) and tries again.
    return ChatGroq(model=name, temperature=0, max_retries=max_retries, **extra)


class LLMWithFallback:
    """Use the first model; if it fails (e.g. its free daily token quota is
    used up), automatically use the next one.

    Why: the free Groq tier gives every MODEL its own limits (for
    gpt-oss-120b: 8,000 tokens per minute and 200,000 per day). One heavy
    question uses ~10,000 tokens, so a demo with many users can use up the
    day's quota. Falling back to another model keeps the app working.

    The graph only needs two things from an LLM: bind_tools() (agent node)
    and ainvoke() (both nodes), so this small class provides exactly those."""

    def __init__(self, models):
        self.models = models

    def bind_tools(self, tools):
        # same class, but every model now knows the 3 tools
        return LLMWithFallback([m.bind_tools(tools) for m in self.models])

    async def ainvoke(self, messages, **kwargs):
        last_error = None
        for model in self.models:
            try:
                response = await model.ainvoke(messages, **kwargs)
            except Exception as error:      # rate limit, server error, ...
                last_error = error
                continue                    # try the next model
            # Some models sometimes write a tool call as plain text
            # ("<tool_call>...") instead of a real tool call: treat it as a
            # bad answer and let the next model try.
            if "<tool_call>" in str(response.content) and model is not self.models[-1]:
                continue
            return response
        raise last_error or RuntimeError("All LLM models failed.")


def get_llm():
    """Chat model with tool calling. Provider is chosen by LLM_PROVIDER."""
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    if provider == "groq":
        if not os.getenv("GROQ_API_KEY"):
            raise RuntimeError("GROQ_API_KEY is not set (put it in .env or Streamlit secrets).")
        main_model = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
        # comma-separated list, tried in order when the main model fails
        backups = [m.strip() for m in os.getenv(
            "LLM_FALLBACK_MODELS", "qwen/qwen3.8-27b,openai/gpt-oss-20b").split(",")
            if m.strip() and m.strip() != main_model]
        names = [main_model, *backups]
        # few retries on the first models (switching is faster than waiting),
        # more on the last one (nothing left to switch to)
        models = [_groq_model(name, 6 if name == names[-1] else 2) for name in names]
        return LLMWithFallback(models)
    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=os.getenv("LLM_MODEL", "gpt-4o-mini"), temperature=0)
    if provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=os.getenv("LLM_MODEL", "gemini-2.0-flash"), temperature=0)
    raise ValueError(f"Unknown LLM_PROVIDER: {provider}")


def get_tools():
    return [predict_churn, search_retention_policies, query_customer_graph]
