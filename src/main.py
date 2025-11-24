#!/usr/bin/env python3
"""
Main entry point for the Bitbucket MCP Server.

This script initializes and runs a streaming stdio-based MCP server
that connects to a self-hosted Bitbucket Server instance.
"""

import sys
import os
import traceback
import logging
from datetime import datetime

# Set up logging to file for visibility when running in MCP framework
# Avoid StreamHandler which could interfere with MCP stdio protocol
script_dir = os.path.dirname(os.path.abspath(__file__))
log_filename = os.path.join(script_dir, "..", "logs", f"bitbucket_mcp_server_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
# Ensure logs directory exists
os.makedirs(os.path.join(script_dir, "..", "logs"), exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename)
    ]
)
logger = logging.getLogger(__name__)

# Add the src directory to the path so we can import our modules
# Ensure the path is absolute to work correctly when running as child process
sys.path.insert(0, script_dir)

from fastmcp import FastMCP
from bitbucket_client import BitbucketClient

# Force reload the config module to ensure settings are loaded correctly
# This is a workaround for potential issues with module loading in MCP context
if 'config' in sys.modules:
    del sys.modules['config']

from config import settings

# Double-check that settings are loaded by explicitly accessing them
# This ensures the .env file is read in the MCP context
bitbucket_url = settings.bitbucket_url
bitbucket_username = settings.bitbucket_username
bitbucket_password = settings.bitbucket_password
bitbucket_token = settings.bitbucket_token

logger.info(f"Settings loaded - URL: {bitbucket_url}")
logger.info(f"Settings loaded - Username: {'*' * len(bitbucket_username) if bitbucket_username else 'None'}")
logger.info(f"Settings loaded - Password: {'*' * len(bitbucket_password) if bitbucket_password else 'None'}")
logger.info(f"Settings loaded - Token: {'*' * len(bitbucket_token) if bitbucket_token else 'None'}")


# Initialize FastMCP app
app = FastMCP("bitbucket-mcp")


def get_bitbucket_client():
    """Create and return a new Bitbucket client instance with explicit SSL verification disabled."""
    logger.debug("Creating Bitbucket client")
    # Get Bitbucket configuration from settings (force re-access to ensure values are current)
    bitbucket_url = settings.bitbucket_url
    username = settings.bitbucket_username
    password = settings.bitbucket_password
    token = settings.bitbucket_token

    logger.debug(f"Bitbucket URL: {bitbucket_url}")
    logger.debug(f"Username set: {bool(username)}")
    logger.debug(f"Password set: {bool(password)}")
    logger.debug(f"Token set: {bool(token)}")

    # Initialize Bitbucket client with additional options that might help with MCP context issues
    client = BitbucketClient(
        url=bitbucket_url,
        username=username or "",
        password=password or "",
        token=token or ""
    )
    logger.debug("Bitbucket client created successfully")
    return client


@app.tool()
def connection_status():
    """Check the connection status to Bitbucket."""
    logger.info("connection_status tool called")
    try:
        logger.debug("Creating Bitbucket client for connection test")
        bitbucket_client = get_bitbucket_client()
        logger.debug("Checking connection")
        connected = bitbucket_client.check_connection()
        logger.info(f"Connection status: {connected}")
        return {
            "connected": connected,
            "url": settings.bitbucket_url,
            "message": "Successfully connected to Bitbucket" if connected
                      else "Failed to connect to Bitbucket"
        }
    except Exception as e:
        logger.error(f"Error in connection_status: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "connected": False,
            "url": settings.bitbucket_url,
            "message": f"Error connecting to Bitbucket: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_projects():
    """Get list of projects from Bitbucket."""
    logger.info("get_projects tool called")
    try:
        logger.debug("Creating Bitbucket client for projects retrieval")
        bitbucket_client = get_bitbucket_client()
        logger.debug("Retrieving projects")
        projects = bitbucket_client.get_projects()
        logger.debug(f"Raw projects response: {projects}")
        project_count = len(projects.get("values", []))
        logger.info(f"Retrieved {project_count} projects")
        return {
            "count": project_count,
            "projects": projects.get("values", [])[:10]  # Limit to first 10
        }
    except Exception as e:
        logger.error(f"Error in get_projects: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "error": f"Error fetching projects: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_repositories(project_key: str, start: int = 0, limit: int = 10):
    """Get repositories for a specific project."""
    logger.info(f"get_repositories tool called for project: {project_key}, start: {start}, limit: {limit}")
    try:
        logger.debug(f"Creating Bitbucket client for repositories retrieval for project: {project_key}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving repositories for project: {project_key}")
        repos = bitbucket_client.get_repositories(project_key, start=start, limit=limit)
        logger.debug(f"Raw repositories response for {project_key}: {repos}")

        all_repos = repos.get("values", [])
        repo_count = len(all_repos)

        logger.info(f"Retrieved {repo_count} repositories for project {project_key}")
        return {
            "project_key": project_key,
            "count": repo_count,
            "repositories": all_repos
        }
    except Exception as e:
        logger.error(f"Error in get_repositories for project {project_key}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "error": f"Error fetching repositories: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_repository_files(project_key: str, repository_slug: str, path: str = "/", start: int = 0, limit: int = 20):
    """Get files in a specific repository path."""
    logger.info(f"get_repository_files tool called for project: {project_key}, repository: {repository_slug}, path: {path}, start: {start}, limit: {limit}")
    try:
        logger.debug(f"Creating Bitbucket client for files retrieval for repository: {project_key}/{repository_slug}, path: {path}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving files for repository: {project_key}/{repository_slug}, path: {path}")
        files = bitbucket_client.get_repository_files(project_key, repository_slug, path)
        logger.debug(f"Raw files response for {project_key}/{repository_slug}/{path}: {files}")

        files_list = files.get("files", []) if files.get("files") else []
        total_files = len(files_list)

        # Apply pagination
        start_idx = start
        end_idx = start + limit
        paginated_files = files_list[start_idx:end_idx]

        logger.info(f"Retrieved {len(paginated_files)} files (out of {total_files} total) for path {path}")
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "path": path,
            "count": len(paginated_files),
            "total_available": total_files,
            "start": start,
            "limit": limit,
            "files": paginated_files
        }
    except Exception as e:
        logger.error(f"Error in get_repository_files for project {project_key}, repository {repository_slug}, path {path}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "path": path,
            "error": f"Error fetching files: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_file_content(project_key: str, repository_slug: str, filename: str):
    """Get content of a specific file in a repository."""
    logger.info(f"get_file_content tool called for project: {project_key}, repository: {repository_slug}, filename: {filename}")
    try:
        logger.debug(f"Creating Bitbucket client for file content retrieval for: {project_key}/{repository_slug}/{filename}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving content for file: {project_key}/{repository_slug}/{filename}")
        content = bitbucket_client.get_file_content(project_key, repository_slug, filename)
        logger.debug(f"Retrieved content for file: {filename}")
        # Limit content size to prevent large responses
        file_content = content.get("content", "")
        if isinstance(file_content, str) and len(file_content) > 10000:  # 10KB limit
            logger.info(f"Truncating content for file {filename} (size: {len(file_content)} chars)")
            content["content"] = file_content[:10000] + "\n... (truncated)"
        logger.info(f"Retrieved content for file: {filename}")
        return content
    except Exception as e:
        logger.error(f"Error in get_file_content for project {project_key}, repository {repository_slug}, filename {filename}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "filename": filename,
            "error": f"Error fetching file content: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_branches(project_key: str, repository_slug: str, start: int = 0, limit: int = 20):
    """Get branches in a specific repository."""
    logger.info(f"get_branches tool called for project: {project_key}, repository: {repository_slug}, start: {start}, limit: {limit}")
    try:
        logger.debug(f"Creating Bitbucket client for branches retrieval for repository: {project_key}/{repository_slug}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving branches for repository: {project_key}/{repository_slug}")
        branches = bitbucket_client.get_branches(project_key, repository_slug)
        logger.debug(f"Retrieved branches for repository: {project_key}/{repository_slug}")

        all_branches = branches.get("branches", []) if branches.get("branches") else []
        branch_count = len(all_branches)

        # Apply pagination
        start_idx = start
        end_idx = start + limit
        paginated_branches = all_branches[start_idx:end_idx]

        logger.info(f"Retrieved {len(paginated_branches)} branches (out of {branch_count} total) for repository {project_key}/{repository_slug}")
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "count": len(paginated_branches),
            "total_available": branch_count,
            "start": start,
            "limit": limit,
            "branches": paginated_branches
        }
    except Exception as e:
        logger.error(f"Error in get_branches for project {project_key}, repository {repository_slug}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "error": f"Error fetching branches: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_commits(project_key: str, repository_slug: str, until: str = "HEAD", start: int = 0, limit: int = 20):
    """Get commits in a specific repository."""
    logger.info(f"get_commits tool called for project: {project_key}, repository: {repository_slug}, until: {until}, start: {start}, limit: {limit}")
    try:
        logger.debug(f"Creating Bitbucket client for commits retrieval for repository: {project_key}/{repository_slug}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving commits for repository: {project_key}/{repository_slug}")
        commits = bitbucket_client.get_commits(project_key, repository_slug, until=until)
        logger.debug(f"Retrieved commits for repository: {project_key}/{repository_slug}")

        commit_list = commits.get("commits", []) if commits.get("commits") else []
        total_commits = len(commit_list)

        # Apply pagination
        start_idx = start
        end_idx = start + limit
        paginated_commits = commit_list[start_idx:end_idx]

        logger.info(f"Retrieved {len(paginated_commits)} commits (out of {total_commits} total) for repository {project_key}/{repository_slug}")
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "count": len(paginated_commits),
            "total_available": total_commits,
            "start": start,
            "limit": limit,
            "commits": paginated_commits
        }
    except Exception as e:
        logger.error(f"Error in get_commits for project {project_key}, repository {repository_slug}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "error": f"Error fetching commits: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_pull_requests(project_key: str, repository_slug: str, state: str = "OPEN", start: int = 0, limit: int = 10):
    """Get pull requests in a specific repository."""
    logger.info(f"get_pull_requests tool called for project: {project_key}, repository: {repository_slug}, state: {state}, start: {start}, limit: {limit}")
    try:
        logger.debug(f"Creating Bitbucket client for pull requests retrieval for repository: {project_key}/{repository_slug}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving pull requests for repository: {project_key}/{repository_slug}")
        pull_requests = bitbucket_client.get_pull_requests(project_key, repository_slug, state=state)
        logger.debug(f"Retrieved pull requests for repository: {project_key}/{repository_slug}")

        pr_list = pull_requests.get("pull_requests", []) if pull_requests.get("pull_requests") else []
        total_prs = len(pr_list)

        # Apply pagination
        start_idx = start
        end_idx = start + limit
        paginated_prs = pr_list[start_idx:end_idx]

        logger.info(f"Retrieved {len(paginated_prs)} pull requests (out of {total_prs} total) for repository {project_key}/{repository_slug}")
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "state": state,
            "count": len(paginated_prs),
            "total_available": total_prs,
            "start": start,
            "limit": limit,
            "pull_requests": paginated_prs
        }
    except Exception as e:
        logger.error(f"Error in get_pull_requests for project {project_key}, repository {repository_slug}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "state": state,
            "error": f"Error fetching pull requests: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_pull_request(project_key: str, repository_slug: str, pull_request_id: int):
    """Get a specific pull request."""
    logger.info(f"get_pull_request tool called for project: {project_key}, repository: {repository_slug}, PR ID: {pull_request_id}")
    try:
        logger.debug(f"Creating Bitbucket client for specific pull request retrieval for PR: {pull_request_id}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving pull request {pull_request_id} for repository: {project_key}/{repository_slug}")
        pull_request = bitbucket_client.get_pull_request(project_key, repository_slug, pull_request_id)
        logger.debug(f"Retrieved pull request {pull_request_id} for repository: {project_key}/{repository_slug}")
        return pull_request.get("pull_request", {})
    except Exception as e:
        logger.error(f"Error in get_pull_request for project {project_key}, repository {repository_slug}, PR ID {pull_request_id}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "repository_slug": repository_slug,
            "pull_request_id": pull_request_id,
            "error": f"Error fetching pull request: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_users(project_key: str = None, start: int = 0, limit: int = 20):
    """Get users in Bitbucket, optionally filtered by project."""
    logger.info(f"get_users tool called for project: {project_key}, start: {start}, limit: {limit}" if project_key else f"get_users tool called for all users, start: {start}, limit: {limit}")
    try:
        logger.debug(f"Creating Bitbucket client for users retrieval for project: {project_key}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving users for project: {project_key}")
        users = bitbucket_client.get_users(project_key)
        logger.debug(f"Retrieved users for project: {project_key}")

        user_list = users.get("users", []) if users.get("users") else []
        total_users = len(user_list)

        # Apply pagination
        start_idx = start
        end_idx = start + limit
        paginated_users = user_list[start_idx:end_idx]

        logger.info(f"Retrieved {len(paginated_users)} users (out of {total_users} total) for project {project_key}")
        return {
            "project_key": project_key,
            "count": len(paginated_users),
            "total_available": total_users,
            "start": start,
            "limit": limit,
            "users": paginated_users
        }
    except Exception as e:
        logger.error(f"Error in get_users for project {project_key}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "error": f"Error fetching users: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def get_project_permissions(project_key: str, groups_start: int = 0, groups_limit: int = 20, users_start: int = 0, users_limit: int = 20):
    """Get permissions for a specific project."""
    logger.info(f"get_project_permissions tool called for project: {project_key}, groups_start: {groups_start}, groups_limit: {groups_limit}, users_start: {users_start}, users_limit: {users_limit}")
    try:
        logger.debug(f"Creating Bitbucket client for permissions retrieval for project: {project_key}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Retrieving permissions for project: {project_key}")
        permissions = bitbucket_client.get_project_permissions(project_key)
        logger.debug(f"Retrieved permissions for project: {project_key}")

        groups_list = permissions.get("groups", []) if permissions.get("groups") else []
        users_list = permissions.get("users", []) if permissions.get("users") else []

        total_groups = len(groups_list)
        total_users = len(users_list)

        # Apply pagination to groups
        groups_start_idx = groups_start
        groups_end_idx = groups_start + groups_limit
        paginated_groups = groups_list[groups_start_idx:groups_end_idx]

        # Apply pagination to users
        users_start_idx = users_start
        users_end_idx = users_start + users_limit
        paginated_users = users_list[users_start_idx:users_end_idx]

        logger.info(f"Retrieved permissions for project {project_key} - {len(paginated_groups)} groups (out of {total_groups}), {len(paginated_users)} users (out of {total_users})")
        return {
            "project_key": project_key,
            "groups_count": len(paginated_groups),
            "users_count": len(paginated_users),
            "total_groups": total_groups,
            "total_users": total_users,
            "groups_start": groups_start,
            "groups_limit": groups_limit,
            "users_start": users_start,
            "users_limit": users_limit,
            "groups": paginated_groups,
            "users": paginated_users
        }
    except Exception as e:
        logger.error(f"Error in get_project_permissions for project {project_key}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "project_key": project_key,
            "error": f"Error fetching project permissions: {str(e)}",
            "traceback": traceback.format_exc()
        }


@app.tool()
def search_repositories(search_query: str, start: int = 0, limit: int = 20):
    """Search for repositories by name or description."""
    logger.info(f"search_repositories tool called with query: {search_query}, start: {start}, limit: {limit}")
    try:
        logger.debug(f"Creating Bitbucket client for repository search with query: {search_query}")
        bitbucket_client = get_bitbucket_client()
        logger.debug(f"Searching repositories with query: {search_query}")
        search_results = bitbucket_client.search_repositories(search_query)
        logger.debug(f"Retrieved search results with query: {search_query}")

        results_list = search_results.get("results", []) if search_results.get("results") else []
        total_results = len(results_list)

        # Apply pagination
        start_idx = start
        end_idx = start + limit
        paginated_results = results_list[start_idx:end_idx]

        logger.info(f"Found {len(paginated_results)} repositories (out of {total_results} total) matching query: {search_query}")
        return {
            "search_query": search_query,
            "count": len(paginated_results),
            "total_available": total_results,
            "start": start,
            "limit": limit,
            "results": paginated_results
        }
    except Exception as e:
        logger.error(f"Error in search_repositories with query {search_query}: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "search_query": search_query,
            "error": f"Error searching repositories: {str(e)}",
            "traceback": traceback.format_exc()
        }


def main():
    """Main entry point."""
    logger.info("Starting Bitbucket MCP Server")
    logger.info(f"Python executable: {sys.executable}")
    logger.info(f"Python path: {sys.path}")
    logger.info(f"Current working directory: {os.getcwd()}")

    # Run the MCP server as a stdio service
    app.run()


if __name__ == "__main__":
    main()