# Agent test logs

Generated: 2026-12-08T21:00:42+00:00  
Model: Groq `openai/gpt-oss-120b` (fallbacks when its quota is used up: `qwen/qwen3.8-27b,openai/gpt-oss-20b`) · max 5 tool iterations

| Case | Iterations | Tools used | Time (s) |
|---|---|---|---|
| a_known_customer | 3 | query_customer_graph, predict_churn, search_retention_policies, predict_churn | 10.7 |
| b_new_customer_full_profile | 1 | predict_churn, query_customer_graph, search_retention_policies | 47.4 |
| c_missing_information | 0 | - | 24.5 |
| d_unknown_customer | 1 | query_customer_graph | 54.8 |
| e_policy_question | 1 | search_retention_policies | 3.5 |

---

## a_known_customer

**Question:** Is customer 2 likely to churn? What offers can we give them?  
**Expected:** graph lookup -> predict_churn with the stored values -> offers / policies

### Iteration log

**Iteration 1 · tool_call**

Tool input:
```json
[
  {
    "tool_name": "query_customer_graph",
    "arguments": {
      "customer_id": 2,
      "query_type": "offers_for_customer"
    }
  }
]
```

**Iteration 1 · tool_execution**

Tool input:
```json
{
  "tool_name": "query_customer_graph",
  "arguments": {
    "customer_id": 2,
    "query_type": "offers_for_customer"
  }
}
```

Tool output:
```json
{
  "status": "ok",
  "tool": "query_customer_graph",
  "data": {
    "customer": {
      "customer_id": 2,
      "age": 30,
      "gender": "Female",
      "tenure": 39,
      "usage_frequency": 14,
      "support_calls": 5,
      "payment_delay": 18,
      "subscription_type": "Standard",
      "contract_length": "Annual",
      "total_spend": 932.0,
      "last_interaction": 17,
      "churn": "1"
    },
    "customer_segments": [
      "High Value",
      "Late Payers",
      "Loyal",
      "Service Frustrated"
    ],
    "eligible_offers": [
      {
        "offer": "Payment Plan Flexibility",
        "benefit": "No late fee for 2 cycles",
        "description": "Split the overdue amount into instalments and move the billing date",
        "segment": "Late Payers",
        "plans": [
          "Premium",
          "Standard",
          "Basic"
        ],
        "conditions_met": [
          "Payment delay is more than 7 days"
        ]
      },
      {
        "offer": "Service Recovery Credit",
        "benefit": "1 month service credit + 90 days priority support",
        "description": "Apology plus a service credit after repeated support problems",
        "segment": "Service Frustrated",
        "plans": [
          "Premium",
          "Standard",
          "Basic"
        ],
        "conditions_met": [
          "At least 5 support calls"
        ]
      }
    ],
    "not_eligible_offers": [
      {
        "offer": "Annual Upgrade Bundle",
        "conditions_not_met": [
          "Contract length is not Annual",
          "Payment delay is at most 15 days"
        ],
        "unknown_conditions": []
      },
      {
        "offer": "Discounted Premium Upgrade",
        "conditions_not_met": [
          "Payment delay is at most 15 days"
        ],
        "unknown_conditions": []
      },
      {
        "offer": "Feature Walkthrough Session",
        "conditions_not_met": [
          "Usage frequency is 8 or less per month"
        ],
        "unknown_conditions": []
      },
      {
        "offer": "New Customer Milestone Reward",
        "conditions_not_met": [
          "Payment delay is at most 15 days",
          "Tenure is 12 months or less"
        ],
        "unknown_conditions": []
      },
      {
        "offer": "Quarterly Prepay Discount",
        "conditions_not_met": [
          "Contract length is Monthly",
          "Payment delay is at most 15 days"
        ],
        "unknown_conditions": []
      },
      {
        "offer": "Win-back Bonus Month",
        "conditions_not_met": [
          "No interaction for 20+ days"
        ],
        "unknown_conditions": []
      }
    ]
  }
}
```

**Iteration 2 · tool_call**

Tool input:
```json
[
  {
    "tool_name": "predict_churn",
    "arguments": {
      "age": 30,
      "contract_length": null,
      "gender": null,
      "last_interaction": null,
      "payment_delay": null,
      "subscription_type": null,
      "support_calls": null,
      "tenure": null,
      "total_spend": null,
      "usage_frequency": null
    }
  },
  {
    "tool_name": "search_retention_policies",
    "arguments": {
      "query": "payment delay 18 days, 5 support calls, high value loyal customer, inactive 17 days",
      "top_k": 3
    }
  }
]
```

**Iteration 2 · tool_execution**

Tool input:
```json
{
  "tool_name": "predict_churn",
  "arguments": {
    "age": 30,
    "contract_length": null,
    "gender": null,
    "last_interaction": null,
    "payment_delay": null,
    "subscription_type": null,
    "support_calls": null,
    "tenure": null,
    "total_spend": null,
    "usage_frequency": null
  }
}
```

Tool output:
```json
{
  "tool": "predict_churn",
  "status": "missing_input",
  "missing_fields": [
    "gender",
    "tenure",
    "usage_frequency",
    "support_calls",
    "payment_delay",
    "subscription_type",
    "contract_length",
    "total_spend",
    "last_interaction"
  ],
  "message": "Ask the user for these values before predicting."
}
```

**Iteration 2 · tool_execution**

Tool input:
```json
{
  "tool_name": "search_retention_policies",
  "arguments": {
    "query": "payment delay 18 days, 5 support calls, high value loyal customer, inactive 17 days",
    "top_k": 3
  }
}
```

Tool output:
```json
{
  "status": "ok",
  "tool": "search_retention_policies",
  "data": {
    "query": "payment delay 18 days, 5 support calls, high value loyal customer, inactive 17 days",
    "topic": null,
    "results": [
      {
        "text": "Payment Delay Recovery Playbook - Serious delay (more than 15 days late)\nAssign a human agent to call the customer. Listen first: the delay may come from dissatisfaction with the service rather than money. If the customer is a long-tenure or high-spend account, consider a one-time late-fee waiver in exchange for enabling automatic payments.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Serious delay (more than 15 days late)",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.66
      },
      {
        "text": "Payment Delay Recovery Playbook - Why payment delay matters\nCustomers who pay late are showing friction, financial pressure, or disengagement. In the churn dataset, Payment Delay is the number of days past due. A rising delay is one of the clearest early warnings that a customer may leave, so it should trigger action before the account is suspended.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Why payment delay matters",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.6149
      },
      {
        "text": "Payment Delay Recovery Playbook - Second response (8 to 15 days late)\nOffer a flexible payment option: a short grace period, splitting the balance into two instalments, or switching the billing date to match the customer's payday. Ask whether a different payment method such as a bank transfer or wallet would be easier.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Second response (8 to 15 days late)",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.6087
      }
    ]
  }
}
```

**Iteration 3 · tool_call**

Tool input:
```json
[
  {
    "tool_name": "predict_churn",
    "arguments": {
      "age": 30,
      "contract_length": "Annual",
      "gender": "Female",
      "last_interaction": 17,
      "payment_delay": 18,
      "subscription_type": "Standard",
      "support_calls": 5,
      "tenure": 39,
      "total_spend": 932,
      "usage_frequency": 14
    }
  }
]
```

**Iteration 3 · tool_execution**

Tool input:
```json
{
  "tool_name": "predict_churn",
  "arguments": {
    "age": 30,
    "contract_length": "Annual",
    "gender": "Female",
    "last_interaction": 17,
    "payment_delay": 18,
    "subscription_type": "Standard",
    "support_calls": 5,
    "tenure": 39,
    "total_spend": 932,
    "usage_frequency": 14
  }
}
```

Tool output:
```json
{
  "tool": "predict_churn",
  "status": "ok",
  "prediction": 1,
  "prediction_label": "likely to churn",
  "churn_probability": 0.9705,
  "risk_level": "high",
  "inputs_used": {
    "Age": 30,
    "Gender": "Female",
    "Tenure": 39,
    "Usage Frequency": 14,
    "Support Calls": 5,
    "Payment Delay": 18,
    "Subscription Type": "Standard",
    "Contract Length": "Annual",
    "Total Spend": 932.0,
    "Last Interaction": 17
  },
  "model": "RandomForest pipeline (ml/churn_pipeline.joblib)"
}
```

**Iteration 4 · final_answer**

### Final answer

## Customer 2 — Churn Risk & Offers

**Risk: HIGH**
- Model (RandomForest pipeline): churn probability **0.97**, label "likely to churn", risk level **high**.
- The graph also records this customer's actual churn flag as **1** (already churned).

**Why (stored profile, graph):**
- Payment delay **18 days** (Late Payers segment)
- **5 support calls** (Service Frustrated segment)
- Last interaction **17 days ago**
- Offsetting positives: 39-month tenure, $932 total spend (High Value, Loyal segments), Standard/Annual plan

**Eligible offers (graph):**
1. **Payment Plan Flexibility** — no late fee for 2 cycles; split the overdue amount into instalments and move the billing date (segment: Late Payers; condition met: delay > 7 days)
2. **Service Recovery Credit** — 1 month service credit + 90 days priority support (segment: Service Frustrated; condition met: ≥5 support calls)

Not eligible: Annual Upgrade Bundle, Discounted Premium Upgrade, Feature Walkthrough, New Customer Milestone Reward, Quarterly Prepay Discount, Win-back Bonus Month (conditions not met, e.g. delay > 15 days, interaction < 20 days).

**Recommended actions (policy doc 01_payment_delay_recovery.md):**
- For a serious delay (>15 days), **assign a human agent to call the customer** and listen first — the delay may stem from service dissatisfaction rather than money.
- Since this is a long-tenure, high-spend account, consider a **one-time late-fee waiver in exchange for enabling automatic payments**.
- Pair with the Service Recovery Credit to address the repeated support problems.

**Suggested message:**
"Hi [name], thanks for being with us for over 3 years — we value that. I noticed your last payment was 18 days late and that you've reached out to support a few times recently. I'd like to waive the late fee and set up a flexible payment plan (no late fees for the next 2 cycles, with a billing date that suits you). As an apology for the support issues, I've also added a 1-month service credit and 90 days of priority support. Could we set up a quick call to get automatic payments enabled?"

*Note: the model prediction is an estimate to support staff judgment, not a final decision.*


---

## b_new_customer_full_profile

**Question:** New customer: female, age 30, Basic plan, Monthly contract, tenure 5 months, uses the service 3 times a month, 8 support calls, payment delay 25 days, total spend 300, last interaction 25 days ago. Will she churn and what should we do?  
**Expected:** predict_churn + offers_for_profile + policy search

### Iteration log

**Iteration 1 · tool_call**

Tool input:
```json
[
  {
    "tool_name": "predict_churn",
    "arguments": {
      "age": 30,
      "contract_length": "Monthly",
      "gender": "Female",
      "last_interaction": 25,
      "payment_delay": 25,
      "subscription_type": "Basic",
      "support_calls": 8,
      "tenure": 5,
      "total_spend": 300,
      "usage_frequency": 3
    }
  },
  {
    "tool_name": "query_customer_graph",
    "arguments": {
      "contract_length": "Monthly",
      "last_interaction": 25,
      "payment_delay": 25,
      "query_type": "offers_for_profile",
      "subscription_type": "Basic",
      "support_calls": 8,
      "tenure": 5,
      "total_spend": 300,
      "usage_frequency": 3
    }
  },
  {
    "tool_name": "search_retention_policies",
    "arguments": {
      "query": "payment delay 25 days, 8 support calls, low usage 3 per month, inactive 25 days, short tenure 5 months, Basic plan monthly contract",
      "top_k": 3
    }
  }
]
```

**Iteration 1 · tool_execution**

Tool input:
```json
{
  "tool_name": "predict_churn",
  "arguments": {
    "age": 30,
    "contract_length": "Monthly",
    "gender": "Female",
    "last_interaction": 25,
    "payment_delay": 25,
    "subscription_type": "Basic",
    "support_calls": 8,
    "tenure": 5,
    "total_spend": 300,
    "usage_frequency": 3
  }
}
```

Tool output:
```json
{
  "tool": "predict_churn",
  "status": "ok",
  "prediction": 1,
  "prediction_label": "likely to churn",
  "churn_probability": 1.0,
  "risk_level": "high",
  "inputs_used": {
    "Age": 30,
    "Gender": "Female",
    "Tenure": 5,
    "Usage Frequency": 3,
    "Support Calls": 8,
    "Payment Delay": 25,
    "Subscription Type": "Basic",
    "Contract Length": "Monthly",
    "Total Spend": 300.0,
    "Last Interaction": 25
  },
  "model": "RandomForest pipeline (ml/churn_pipeline.joblib)"
}
```

**Iteration 1 · tool_execution**

Tool input:
```json
{
  "tool_name": "query_customer_graph",
  "arguments": {
    "contract_length": "Monthly",
    "last_interaction": 25,
    "payment_delay": 25,
    "query_type": "offers_for_profile",
    "subscription_type": "Basic",
    "support_calls": 8,
    "tenure": 5,
    "total_spend": 300,
    "usage_frequency": 3
  }
}
```

Tool output:
```json
{
  "status": "ok",
  "tool": "query_customer_graph",
  "data": {
    "profile": {
      "subscription_type": "Basic",
      "contract_length": "Monthly",
      "payment_delay": 25,
      "support_calls": 8,
      "usage_frequency": 3,
      "tenure": 5,
      "last_interaction": 25,
      "total_spend": 300.0
    },
    "customer_segments": [
      "Flexible Contract",
      "Inactive",
      "Late Payers",
      "Low Engagement",
      "New Customers",
      "Service Frustrated"
    ],
    "eligible_offers": [
      {
        "offer": "Feature Walkthrough Session",
        "benefit": "Free 30-minute onboarding call",
        "description": "Free session with a specialist showing the main features of the plan",
        "segment": "Low Engagement",
        "plans": [
          "Premium",
          "Standard",
          "Basic"
        ],
        "conditions_met": [
          "Usage frequency is 8 or less per month"
        ]
      },
      {
        "offer": "Payment Plan Flexibility",
        "benefit": "No late fee for 2 cycles",
        "description": "Split the overdue amount into instalments and move the billing date",
        "segment": "Late Payers",
        "plans": [
          "Premium",
          "Standard",
          "Basic"
        ],
        "conditions_met": [
          "Payment delay is more than 7 days"
        ]
      },
      {
        "offer": "Service Recovery Credit",
        "benefit": "1 month service credit + 90 days priority support",
        "description": "Apology plus a service credit after repeated support problems",
        "segment": "Service Frustrated",
        "plans": [
          "Premium",
          "Standard",
          "Basic"
        ],
        "conditions_met": [
          "At least 5 support calls"
        ]
      },
      {
        "offer": "Win-back Bonus Month",
        "benefit": "1 bonus month if they return within 14 days",
        "description": "Time-limited bonus month for customers who went silent",
        "segment": "Inactive",
        "plans": [
          "Premium",
          "Basic",
          "Standard"
        ],
        "conditions_met": [
          "No interaction for 20+ days"
        ]
      }
    ],
    "not_eligible_offers": [
      {
        "offer": "New Customer Milestone Reward",
        "conditions_not_met": [
          "Payment delay is at most 15 days"
        ],
        "unknown_conditions": []
      },
      {
        "offer": "Quarterly Prepay Discount",
        "conditions_not_met": [
          "Payment delay is at most 15 days"
        ],
        "unknown_conditions": []
      }
    ]
  }
}
```

**Iteration 1 · tool_execution**

Tool input:
```json
{
  "tool_name": "search_retention_policies",
  "arguments": {
    "query": "payment delay 25 days, 8 support calls, low usage 3 per month, inactive 25 days, short tenure 5 months, Basic plan monthly contract",
    "top_k": 3
  }
}
```

Tool output:
```json
{
  "status": "ok",
  "tool": "search_retention_policies",
  "data": {
    "query": "payment delay 25 days, 8 support calls, low usage 3 per month, inactive 25 days, short tenure 5 months, Basic plan monthly contract",
    "topic": null,
    "results": [
      {
        "text": "Payment Delay Recovery Playbook - Why payment delay matters\nCustomers who pay late are showing friction, financial pressure, or disengagement. In the churn dataset, Payment Delay is the number of days past due. A rising delay is one of the clearest early warnings that a customer may leave, so it should trigger action before the account is suspended.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Why payment delay matters",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.5372
      },
      {
        "text": "Payment Delay Recovery Playbook - Serious delay (more than 15 days late)\nAssign a human agent to call the customer. Listen first: the delay may come from dissatisfaction with the service rather than money. If the customer is a long-tenure or high-spend account, consider a one-time late-fee waiver in exchange for enabling automatic payments.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Serious delay (more than 15 days late)",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.5238
      },
      {
        "text": "Retention Communication Guidelines - Match the offer to the problem\nA discount does not fix a service failure, and an apology does not fix a price problem. First identify the real driver of risk, then choose the right action: payment flexibility for payment delay, service recovery for support problems, re-engagement for low usage.",
        "source": "09_retention_communication_guidelines.md",
        "title": "Retention Communication Guidelines",
        "section": "Match the offer to the problem",
        "topic": "communication",
        "risk_signal": "general",
        "score": 0.5146
      }
    ]
  }
}
```

**Iteration 2 · final_answer**

### Final answer

## Risk
**High churn risk.** The ML model (RandomForest pipeline) predicts churn with **probability 1.0 — "likely to churn."** This is an estimate to support your judgment, not a final decision.

## Why (risk signals)
- **Payment delay 25 days** — per the *Payment Delay Recovery Playbook* (01_payment_delay_recovery.md), delays over 15 days are a serious early warning and should trigger action before suspension.
- **8 support calls** — repeated support problems signal service frustration.
- **Low usage (3/month)** and **inactive 25 days** — disengagement signals.
- **Short tenure (5 months) + Monthly contract + Basic plan** — little lock-in.

The graph places her in segments: *Flexible Contract, Inactive, Late Payers, Low Engagement, New Customers, Service Frustrated*.

## Eligible offers (from the customer graph)
1. **Payment Plan Flexibility** — no late fee for 2 cycles; split the overdue amount into instalments and move the billing date (Late Payers).
2. **Service Recovery Credit** — 1 month service credit + 90 days priority support (Service Frustrated, 5+ support calls).
3. **Feature Walkthrough Session** — free 30-minute onboarding call with a specialist (Low Engagement).
4. **Win-back Bonus Month** — 1 bonus month if she returns within 14 days (Inactive, 20+ days silent).

Not eligible: *New Customer Milestone Reward* and *Quarterly Prepay Discount* (both require payment delay ≤ 15 days).

## Recommended actions
Per the *Retention Communication Guidelines* (09_retention_communication_guidelines.md): match the offer to the real driver — payment flexibility for the delay, service recovery for the support problems, re-engagement for low usage.
1. **Assign a human agent to call her** (required for >15-day delay). Listen first — the delay may stem from dissatisfaction rather than money.
2. Offer **Payment Plan Flexibility** to clear the 25-day arrears.
3. Offer the **Service Recovery Credit** to address the 8 support calls.
4. Book the **Feature Walkthrough** to lift usage, and mention the **Win-back Bonus Month** as a 14-day incentive to re-engage.

## Suggested message
"Hi [Name], I'm calling because your last payment is 25 days overdue and we want to make sure everything is okay. We'd like to waive late fees for the next two cycles and split the balance into instalments at a billing date that suits you. We also hear that support has been frustrating — as an apology, we've added a one-month service credit plus 90 days of priority support. I'd also love to set up a free 30-minute session to show you the features you may be missing, and if you re-engage within the next 14 days we'll add a bonus month on top. How does that sound?"


---

## c_missing_information

**Question:** Predict churn for a 40 year old customer.  
**Expected:** ask the user for the missing fields, no repeated tool calls

### Iteration log

**Iteration 1 · final_answer**

### Final answer

I can't run the churn model with just age — it needs 10 features. Please provide the rest:

- Gender (Male/Female)
- Tenure (months)
- Usage frequency (uses per month)
- Support calls
- Payment delay (days late)
- Subscription type (Basic/Standard/Premium)
- Contract length (Monthly/Quarterly/Annual)
- Total spend
- Last interaction (days since last contact)

Send those and I'll predict the churn risk right away.


---

## d_unknown_customer

**Question:** Is customer 999999999 likely to churn?  
**Expected:** graph returns not_found -> explain it gracefully

### Iteration log

**Iteration 1 · tool_call**

Tool input:
```json
[
  {
    "tool_name": "query_customer_graph",
    "arguments": {
      "customer_id": 999999999,
      "query_type": "offers_for_customer"
    }
  }
]
```

**Iteration 1 · tool_execution**

Tool input:
```json
{
  "tool_name": "query_customer_graph",
  "arguments": {
    "customer_id": 999999999,
    "query_type": "offers_for_customer"
  }
}
```

Tool output:
```json
{
  "status": "not_found",
  "tool": "query_customer_graph",
  "error": "Customer 999999999 is not in the graph"
}
```

**Iteration 2 · final_answer**

### Final answer

I couldn't find customer **999999999** in our customer database (the graph returned "not found"), so I can't pull a stored profile or run a churn prediction for them.

To help, I'd need either:
- The correct customer ID, or
- Their 10 profile details: age, gender, tenure (months), usage frequency (uses/month), support calls, payment delay (days late), subscription type (Basic/Standard/Premium), contract length (Monthly/Quarterly/Annual), total spend, and days since last interaction.

Which would you like to provide?


---

## e_policy_question

**Question:** What does our retention policy say about customers who pay late?  
**Expected:** only search_retention_policies (ChromaDB)

### Iteration log

**Iteration 1 · tool_call**

Tool input:
```json
[
  {
    "tool_name": "search_retention_policies",
    "arguments": {
      "query": "customers who pay late, payment delay retention actions",
      "topic": "payment_delay"
    }
  }
]
```

**Iteration 1 · tool_execution**

Tool input:
```json
{
  "tool_name": "search_retention_policies",
  "arguments": {
    "query": "customers who pay late, payment delay retention actions",
    "topic": "payment_delay"
  }
}
```

Tool output:
```json
{
  "status": "ok",
  "tool": "search_retention_policies",
  "data": {
    "query": "customers who pay late, payment delay retention actions",
    "topic": "payment_delay",
    "results": [
      {
        "text": "Payment Delay Recovery Playbook - Why payment delay matters\nCustomers who pay late are showing friction, financial pressure, or disengagement. In the churn dataset, Payment Delay is the number of days past due. A rising delay is one of the clearest early warnings that a customer may leave, so it should trigger action before the account is suspended.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Why payment delay matters",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.7585
      },
      {
        "text": "Payment Delay Recovery Playbook - Serious delay (more than 15 days late)\nAssign a human agent to call the customer. Listen first: the delay may come from dissatisfaction with the service rather than money. If the customer is a long-tenure or high-spend account, consider a one-time late-fee waiver in exchange for enabling automatic payments.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Serious delay (more than 15 days late)",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.6938
      },
      {
        "text": "Payment Delay Recovery Playbook - Second response (8 to 15 days late)\nOffer a flexible payment option: a short grace period, splitting the balance into two instalments, or switching the billing date to match the customer's payday. Ask whether a different payment method such as a bank transfer or wallet would be easier.",
        "source": "01_payment_delay_recovery.md",
        "title": "Payment Delay Recovery Playbook",
        "section": "Second response (8 to 15 days late)",
        "topic": "payment_delay",
        "risk_signal": "payment_delay",
        "score": 0.6324
      }
    ]
  }
}
```

**Iteration 2 · final_answer**

### Final answer

Here's what the retention policy says about late-paying customers (source: **01_payment_delay_recovery.md**):

**Why it matters**
- Late payment signals friction, financial pressure, or disengagement.
- A rising delay is one of the clearest early warnings of churn, so action should be taken **before the account is suspended**.

**Actions by severity**

- **8–15 days late (second response):** Offer a flexible payment option — a short grace period, splitting the balance into two instalments, or switching the billing date to match the customer's payday. Also ask whether a different payment method (bank transfer, wallet) would be easier.

- **More than 15 days late (serious delay):** Assign a human agent to call the customer. Listen first — the delay may stem from dissatisfaction with the service rather than money. For long-tenure or high-spend accounts, consider a **one-time late-fee waiver in exchange for enabling automatic payments**.

Want me to look up a specific customer's payment delay and check which offers they're eligible for?
