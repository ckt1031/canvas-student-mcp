"""FastMCP CLI entrypoint: ``fastmcp run server.py:mcp``."""

from dotenv import find_dotenv, load_dotenv

from canvas_student_mcp.server import mcp

load_dotenv(find_dotenv(usecwd=True))

__all__ = ["mcp"]
