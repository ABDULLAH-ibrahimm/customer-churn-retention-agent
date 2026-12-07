# Customer Churn Retention Agent

An agent that predicts whether a customer is likely to churn and recommends how to keep them,
by combining a machine learning model, a graph database of customer facts, and a vector
database of retention advice.

## Architecture
| Component | Role | Folder |
|---|---|---|
| Machine Learning (Random Forest) | Predicts churn from customer features | `ml/` |
| ChromaDB | Semantic search over retention documents ("what should we do?") | `chromadb_module/` |
| Neo4j | Customer facts and relationships ("who is this customer?") | `neo4j_module/` |
| LangGraph agent, LLM integration, Streamlit UI | Connect everything | *in progress* |

## Project structure
```text
ml/                Customer_Churn.ipynb, model_RF.pkl
chromadb_module/   chunking, embeddings, ingestion, semantic search, vector_service.py
neo4j_module/      schema, CSV import, Cypher queries, graph_service.py
```

## Dataset
Not included in the repository (too large). Download the customer churn dataset
(`customer_churn_dataset-training-master.csv`, 440,832 rows) and keep it outside git.
The notebook uses a Colab path (`/content/Bank_Churn.csv`); change it to your local path.

## Setup
Each module has its own `requirements.txt` and README. Use a separate virtual environment
or install both:
```bash
pip install -r neo4j_module/requirements.txt
pip install -r chromadb_module/requirements.txt
```
- **Neo4j:** copy `.env.example` to `.env`, set your password, run `import_data.py` (see `neo4j_module/README.md`). Never commit `.env`.
- **ChromaDB:** run `python ingest.py` inside `chromadb_module/` (see `chromadb_module/README_ChromaDB_Person2.md`).

## Public functions for the agent
- Neo4j: `graph_service.py` -> `customer_profile_tool`, `churn_customers_tool`, `subscription_churn_summary_tool`, `subscription_customers_tool`, `graph_statistics_tool`
- ChromaDB: `vector_service.py` -> `retention_search_tool`, `retention_topic_search_tool`, `retention_for_customer_tool`, `vector_statistics_tool`

Both modules have top-level files with generic names, so run each module from inside its own folder
(or add the folder to `PYTHONPATH` one at a time) to avoid import conflicts.

## Team
| Person | Responsibility |
|---|---|
| 1 | Machine learning model |
| 2 | ChromaDB retention knowledge base |
| 3 | Neo4j graph |
| 4 | LangGraph workflow |
| 5 | LLM and integration |
| 6 | Streamlit UI, testing, documentation |
