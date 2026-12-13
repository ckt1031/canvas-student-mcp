"""Configure OIDC only when FastMCP builds an HTTP application."""

import os

from fastmcp import FastMCP
from fastmcp.server.auth.oidc_proxy import OIDCProxy


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"{name} is required when HTTP authentication is enabled")
    return value


def http_auth() -> OIDCProxy | None:
    enabled = os.getenv("MCP_HTTP_AUTH_ENABLED", "true").strip().lower()
    if enabled == "false":
        return None
    if enabled != "true":
        raise ValueError("MCP_HTTP_AUTH_ENABLED must be true or false")

    # FastMCP's default encrypted file store derives its key from the client secret.
    return OIDCProxy(
        base_url=required_env("MCP_BASE_URL").rstrip("/"),
        client_id=required_env("MCP_OIDC_CLIENT_ID"),
        client_secret=required_env("MCP_OIDC_CLIENT_SECRET"),
        config_url=required_env("MCP_OIDC_CONFIG_URL"),
        audience=os.getenv("MCP_OIDC_AUDIENCE") or None,
        valid_scopes=os.getenv("MCP_OIDC_SCOPES", "openid offline_access").split(),
    )


class CanvasMCP(FastMCP):
    def http_app(self, *args, **kwargs):
        if self.auth is None:
            self.auth = http_auth()
        return super().http_app(*args, **kwargs)
