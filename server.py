import sqlite3
from pathlib import Path
import chromadb
from fastmcp import FastMCP

mcp = FastMCP("Local Analyst MCP+RAG Server")

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "company.db")
CHROMA_PATH = str(BASE_DIR / "chroma_db")

# --- RAG Tool ---
@mcp.tool()
def search_policy_docs(query: str) -> str:
    """Search company policy documents and business rules using RAG (ChromaDB)."""
    try:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
        collection = client.get_collection("policy_docs")
        results = collection.query(query_texts=[query], n_results=2)
        docs = results.get("documents", [[]])[0]
        return "\n".join(docs) if docs else "No matching policy rules found."
    except Exception as e:
        return f"RAG Error: {type(e).__name__}: {e}"

# --- SQL Tools ---
@mcp.tool()
def list_tables() -> list[str]:
    """List all tables in the local SQLite database."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in cur.fetchall()]

@mcp.tool()
def describe_table(table_name: str) -> list[dict]:
    """Get column names and data types for a specific table."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(f"PRAGMA table_info({table_name})")
        return [{"column": row[1], "type": row[2]} for row in cur.fetchall()]

@mcp.tool()
def run_select_query(sql_query: str) -> list[dict]:
    """Run a read-only SELECT query on the SQLite database."""
    if not sql_query.strip().upper().startswith("SELECT"):
        raise ValueError("Security rule: Only SELECT queries are allowed.")
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql_query)
        return [dict(row) for row in cur.fetchmany(50)]

if __name__ == "__main__":
    mcp.run()