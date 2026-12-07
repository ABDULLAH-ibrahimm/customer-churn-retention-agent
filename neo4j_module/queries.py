from database import run_query

def get_customer_by_id(customer_id):
    query = """
    MATCH (c:Customer {customer_id: $customer_id})
    OPTIONAL MATCH (c)-[:HAS_GENDER]->(g:Gender)
    OPTIONAL MATCH (c)-[:HAS_SUBSCRIPTION_TYPE]->(s:SubscriptionType)
    OPTIONAL MATCH (c)-[:HAS_CONTRACT_LENGTH]->(cl:ContractLength)
    OPTIONAL MATCH (c)-[:HAS_CHURN_STATUS]->(cs:ChurnStatus)
    RETURN c.customer_id AS customer_id,
           c.age AS age,
           g.value AS gender,
           c.tenure AS tenure,
           c.usage_frequency AS usage_frequency,
           c.support_calls AS support_calls,
           c.payment_delay AS payment_delay,
           s.value AS subscription_type,
           cl.value AS contract_length,
           c.total_spend AS total_spend,
           c.last_interaction AS last_interaction,
           cs.value AS churn
    """
    results = run_query(query, {"customer_id": int(customer_id)})
    return results[0] if results else None

def get_customers_by_churn(churn, limit=20):
    query = """
    MATCH (c:Customer)-[:HAS_CHURN_STATUS]->(cs:ChurnStatus {value: $churn})
    RETURN c.customer_id AS customer_id,
           c.age AS age,
           c.tenure AS tenure,
           c.support_calls AS support_calls,
           c.payment_delay AS payment_delay,
           c.total_spend AS total_spend,
           cs.value AS churn
    ORDER BY c.customer_id
    LIMIT $limit
    """
    return run_query(query, {"churn": str(int(churn)), "limit": int(limit)})

def count_by_subscription_and_churn():
    query = """
    MATCH (c:Customer)-[:HAS_SUBSCRIPTION_TYPE]->(s:SubscriptionType)
    MATCH (c)-[:HAS_CHURN_STATUS]->(cs:ChurnStatus)
    RETURN s.value AS subscription_type,
           cs.value AS churn,
           count(c) AS customer_count
    ORDER BY subscription_type, churn
    """
    return run_query(query)

def get_customers_by_subscription(subscription_type, limit=20):
    query = """
    MATCH (c:Customer)-[:HAS_SUBSCRIPTION_TYPE]->(s:SubscriptionType {value: $subscription_type})
    OPTIONAL MATCH (c)-[:HAS_CHURN_STATUS]->(cs:ChurnStatus)
    RETURN c.customer_id AS customer_id,
           c.age AS age,
           s.value AS subscription_type,
           cs.value AS churn
    ORDER BY c.customer_id
    LIMIT $limit
    """
    return run_query(query, {
        "subscription_type": subscription_type,
        "limit": int(limit)
    })

def get_graph_counts():
    query = """
    MATCH (c:Customer)
    WITH count(c) AS customers
    MATCH (g:Gender)
    WITH customers, count(g) AS genders
    MATCH (s:SubscriptionType)
    WITH customers, genders, count(s) AS subscription_types
    MATCH (cl:ContractLength)
    WITH customers, genders, subscription_types, count(cl) AS contract_lengths
    MATCH (cs:ChurnStatus)
    RETURN customers, genders, subscription_types,
           contract_lengths, count(cs) AS churn_statuses
    """
    results = run_query(query)
    return results[0] if results else {}
