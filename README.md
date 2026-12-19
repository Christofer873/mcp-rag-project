# Local MCP + RAG Data Analyst Copilot

A local AI Data Analyst Copilot that combines **RAG (Retrieval-Augmented Generation)** for unstructured company policies with **MCP (Model Context Protocol)** for read-only SQL querying on live databases.

## Architecture
- **MCP Server (`server.py`):** Built with `FastMCP`, exposes safe read-only tools for SQLite (`list_tables`, `describe_table`, `run_select_query`) and ChromaDB (`search_policy_docs`).
- **RAG Vector Store (`chroma_db/`):** Stores company policy rules (SLA delivery timelines, penalty rates, product tiers, and GST rules).
- **Database (`company.db`):** Local SQLite database containing `orders` and `products` tables.
- **Client & LLM (`app.py`):** Connects **Gemini** to the MCP server over `stdio` to answer plain-English business questions by combining policy lookups with live SQL results.

## Example Query
**Question:** *"Which orders missed the SLA, and what is the total penalty amount in INR?"*
1. Retrieves the 5-day / 10% late delivery penalty rule from ChromaDB via RAG.
2. Queries the `orders` table in SQLite via MCP.
3. Flags Order 1 (7 days, ₹5,500) and Order 3 (6 days, ₹350) for a total penalty of **₹5,850 INR**.

## Setup & Usage
1. Create a Python 3.12 virtual environment and install dependencies (`fastmcp`, `chromadb`, `google-genai`, `python-dotenv`, and `tokenizers<0.21`).
2. Add your `GEMINI_API_KEY` to a local `.env` file.
3. Run `python setup_data.py` to populate `company.db` and `chroma_db`.
4. Run `python app.py` to start the copilot.
