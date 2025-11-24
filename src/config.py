"""
Configuration for the Bitbucket MCP Server.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings.

    These settings can be overridden by environment variables.
    """

    # Bitbucket settings
    bitbucket_url: str = "http://bitbucket.digital.vn"
    bitbucket_username: Optional[str] = None
    bitbucket_password: Optional[str] = None
    bitbucket_token: Optional[str] = None

    # FastMCP settings
    fastmcp_host: str = "0.0.0.0"
    fastmcp_port: int = 3000

    class Config:
        # Use absolute path to .env file to ensure it's found regardless of working directory
        env_file = str(Path(__file__).parent.parent / ".env")
        env_prefix = ""


# Create a global settings instance
settings = Settings()