"""The same lookup_claim tool, also served as an MCP server at /mcp for other agents."""
import os

from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

from app.agent import lookup_claim

mcp = MCPServer("TechTrapture Claims Desk", log_level="WARNING")
mcp.tool()(lookup_claim)

# Unlisted hosts get a 421: list the hostnames this server is really called on (exact match, port optional).
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost:*,127.0.0.1:*").split(",")
mcp_app = mcp.streamable_http_app(
    streamable_http_path="/",
    stateless_http=True,
    transport_security=TransportSecuritySettings(allowed_hosts=ALLOWED_HOSTS),
)
