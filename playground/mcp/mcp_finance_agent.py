"""
MCP (Model Context Protocol) with Google ADK - Yahoo Finance Example

This script demonstrates how to use MCP tools with Google ADK.
Run this from the terminal: python mcp_finance_agent.py

Reference: https://github.com/AgentX-ai/yahoo-finance-server
"""

import asyncio
import os
import uuid
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams


# Configure retry options
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)


async def main():
    print("=" * 60)
    print("MCP (Model Context Protocol) with Google ADK")
    print("Yahoo Finance MCP Server Example")
    print("=" * 60)

    # Create Yahoo Finance MCP Toolset
    print("\n📡 Connecting to Yahoo Finance MCP server...")
    yahoo_finance_mcp = McpToolset(
        connection_params=StdioConnectionParams(
            server_params={
                "command": "npx",
                "args": ["-y", "yahoo-finance-mcp"],
            }
        )
    )
    print("✅ Yahoo Finance MCP Toolset configured.")

    # Create the finance agent
    root_agent = LlmAgent(
        model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
        name='finance_agent',
        instruction="""
            You are a helpful financial assistant that can answer questions about stocks,
            market data, and financial information.

            Use the available MCP tools to:
            - Get stock quotes and prices
            - Look up company information
            - Get historical stock data
            
            Always provide accurate, up-to-date financial information.
        """,
        tools=[yahoo_finance_mcp]
    )
    print("✅ Finance Agent created with Yahoo Finance MCP!")

    # Setup runner
    APP_NAME = "FinanceAgentApp"
    USER_ID = "user_123"

    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    print("✅ Runner created.")

    # Interactive query loop
    print("\n" + "=" * 60)
    print("Finance Agent Ready! Ask questions about stocks.")
    print("Type 'quit' to exit.")
    print("=" * 60)

    while True:
        try:
            query = input("\n🧑 You > ").strip()

            if query.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break

            if not query:
                continue

            # Create a new session for each query
            session_id = "session_" + str(uuid.uuid4())
            session = await session_service.create_session(
                app_name=APP_NAME,
                user_id=USER_ID,
                session_id=session_id
            )

            print(f"\n🤖 Agent > ", end="", flush=True)

            async for event in runner.run_async(
                user_id=USER_ID,
                session_id=session.id,
                new_message=types.Content(role="user", parts=[types.Part(text=query)])
            ):
                if event.content and event.content.parts:
                    text = event.content.parts[0].text
                    if text and text != "None":
                        print(text)

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

    # Cleanup
    await yahoo_finance_mcp.close()
    print("✅ MCP connection closed.")


if __name__ == "__main__":
    asyncio.run(main())
