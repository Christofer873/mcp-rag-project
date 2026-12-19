import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from fastmcp import Client

load_dotenv()
gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

async def main():
    server_path = Path("server.py").resolve()

    async with Client(server_path) as mcp_client:
        # Wrap MCP tools as lightweight async functions
        async def search_policy_docs(query: str) -> str:
            """Search company policy documents and business rules using RAG (ChromaDB)."""
            res = await mcp_client.call_tool("search_policy_docs", {"query": query})
            return res.content[0].text

        async def list_tables() -> str:
            """List all tables in the local SQLite database."""
            res = await mcp_client.call_tool("list_tables", {})
            return res.content[0].text

        async def describe_table(table_name: str) -> str:
            """Get column names and data types for a specific table."""
            res = await mcp_client.call_tool("describe_table", {"table_name": table_name})
            return res.content[0].text

        async def run_select_query(sql_query: str) -> str:
            """Run a read-only SELECT query on the SQLite database."""
            res = await mcp_client.call_tool("run_select_query", {"sql_query": sql_query})
            return res.content[0].text

        chat = gemini_client.aio.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a Data Analyst Copilot with access to BOTH a company policy RAG store "
                    "and a live SQLite database via MCP. Always check policy rules with search_policy_docs "
                    "when questions involve SLAs, tiers, taxes, or penalties, and inspect schemas before writing SQL."
                ),
                temperature=0,
                tools=[search_policy_docs, list_tables, describe_table, run_select_query],
            ),
        )

        print("🚀 Local MCP + RAG Copilot Ready! Type 'exit' to quit.\n")
        while True:
            question = input("You: ")
            if question.strip().lower() in ("exit", "quit"):
                break
            response = await chat.send_message(question)
            print(f"\nCopilot: {response.text}\n")

if __name__ == "__main__":
    asyncio.run(main())