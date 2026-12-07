"""
Public functions intended for the LangGraph/LLM integration (Person 5).
These functions only query facts stored from the supplied CSV.
"""
from queries import (
    get_customer_by_id,
    get_customers_by_churn,
    count_by_subscription_and_churn,
    get_customers_by_subscription,
    get_graph_counts,
)

def customer_profile_tool(customer_id: int):
    """Return the dataset fields and linked categorical values for one CustomerID."""
    return get_customer_by_id(customer_id)

def churn_customers_tool(churn: int, limit: int = 20):
    """Return customers whose dataset Churn value equals 0 or 1."""
    if churn not in (0, 1):
        raise ValueError("churn must be 0 or 1")
    return get_customers_by_churn(churn, limit)

def subscription_churn_summary_tool():
    """Count dataset customers by Subscription Type and Churn value."""
    return count_by_subscription_and_churn()

def subscription_customers_tool(subscription_type: str, limit: int = 20):
    """Return customers with an exact Subscription Type value from the dataset."""
    allowed = {"Basic", "Standard", "Premium"}
    if subscription_type not in allowed:
        raise ValueError(f"subscription_type must be one of: {', '.join(sorted(allowed))}")
    return get_customers_by_subscription(subscription_type, limit)

def graph_statistics_tool():
    """Return counts of graph nodes created from dataset values."""
    return get_graph_counts()
