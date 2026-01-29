"""
Finance Agent with Yahoo Finance MCP

This agent uses MCP (Model Context Protocol) to connect to the Yahoo Finance
MCP server for real-time stock data.

Run with: adk web .
"""

from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.genai import types

# Configure Retry Options
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)

# Create Yahoo Finance MCP Toolset
#
# How this works:
# 1. When the agent runs, ADK executes: npx -y yahoo-finance-mcp
# 2. npx downloads the yahoo-finance-mcp package (if not already cached)
# 3. The MCP server starts as a LOCAL subprocess on your machine
# 4. ADK communicates with it via stdin/stdout (stdio protocol)
# 5. The server exposes tools like get_quote, get_chart, search_symbols
# 6. Your agent can now call these tools to fetch real-time stock data

yahoo_finance_mcp = McpToolset(
    connection_params=StdioConnectionParams(
        server_params={
            "command": "npx",
            "args": ["-y", "yahoo-finance-mcp"],
        }
    )
)

# Create the Finance Agent
root_agent = LlmAgent(
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    name="finance_agent",
    description="A financial assistant that uses Yahoo Finance MCP to get real-time stock data, company info, and market analysis.",
    instruction="""
        You are a helpful financial assistant that can answer questions about stocks,
        market data, and financial information.

        Use the available MCP tools to:
        - Get stock quotes and prices
        - Look up company information
        - Get historical stock data
        - Search for stock symbols
        
        Always provide accurate, up-to-date financial information.
        Include relevant metrics like price, volume, market cap when discussing stocks.
    """,
    tools=[yahoo_finance_mcp]
)
from .agent import root_agent

