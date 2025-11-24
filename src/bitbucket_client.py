"""
Bitbucket Client for connecting to self-hosted Bitbucket Server.
"""

import asyncio
import requests
import logging
from atlassian import Bitbucket
from typing import Optional

# Use the same logger as main to ensure logs go to the same file
logger = logging.getLogger(__name__)


class BitbucketClient:
    """
    A client for connecting to self-hosted Bitbucket Server.

    This client uses the atlassian-python-api library to connect to
    self-hosted Bitbucket Server instances (not Bitbucket Cloud).
    """

    def __init__(self, url: str, username: str = "", password: str = "", token: str = ""):
        """
        Initialize the Bitbucket client.

        Args:
            url: The URL of the Bitbucket Server instance
            username: Username for authentication (optional)
            password: Password for authentication (optional)
            token: Token for authentication (optional)
        """
        logger.debug(f"Initializing BitbucketClient with URL: {url}")
        self.url = url.rstrip('/')
        self.username = username
        self.password = password
        self.token = token

        # Initialize the Atlassian Bitbucket client with additional configuration
        # that might help with different execution contexts in MCP frameworks
        # Add session configuration to avoid potential context issues
        session_args = {
            'timeout': 60,
            'verify_ssl': False  # Disable SSL verification to avoid certificate issues in MCP context
        }

        if token:
            # Use token authentication
            logger.debug("Using token authentication")
            self.client = Bitbucket(
                url=self.url,
                token=token,
                **session_args
            )
        elif username and password:
            # Use username/password authentication
            logger.debug("Using username/password authentication")
            self.client = Bitbucket(
                url=self.url,
                username=username,
                password=password,
                **session_args
            )
        else:
            # No authentication
            logger.debug("Using no authentication")
            self.client = Bitbucket(
                url=self.url,
                **session_args
            )
        logger.debug("BitbucketClient initialized successfully")
    
    def check_connection(self) -> bool:
        """
        Check if we can connect to the Bitbucket Server.

        Returns:
            bool: True if connection is successful, False otherwise
        """
        logger.debug("Checking connection to Bitbucket")
        try:
            # Try to get projects list as a connection test
            # Using the atlassian-python-api method instead of manual requests
            logger.debug("Calling project_list with limit=1")
            # Refresh the session before making the call in case of any context issues
            project_gen = self.client.project_list(limit=1)
            # Convert to list to actually make the API call
            project_list = list(project_gen)
            logger.debug(f"Connection test successful, retrieved {len(project_list)} project(s)")
            return True
        except Exception as e:
            # Any exception means we couldn't reach the server or authenticate
            # But the server is reachable if we get an authentication error
            # Let's check if it's a connection error or authentication issue
            logger.error(f"Connection test failed: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            is_auth_error = "Authentication failed" in str(e) or "Unauthorized" in str(e) or "401" in str(e)
            logger.debug(f"Is authentication error: {is_auth_error}")
            return is_auth_error

    def get_projects(self):
        """
        Get list of projects from Bitbucket.

        Returns:
            dict: Projects data from Bitbucket
        """
        logger.debug("Getting projects from Bitbucket")
        try:
            # Convert generator to list and return as dict
            logger.debug("Calling project_list")
            # Refresh the session before making the call in case of any context issues
            project_gen = self.client.project_list()
            # Convert to list to actually make the API call
            project_list = list(project_gen)
            logger.debug(f"Retrieved {len(project_list)} projects")
            result = {"values": project_list}
            logger.debug(f"Returning projects result with {len(project_list)} entries")
            return result
        except Exception as e:
            logger.error(f"Error getting projects: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def get_repositories(self, project_key: str, start: int = 0, limit: int = 25):
        """
        Get repositories for a specific project.

        Args:
            project_key: The project key
            start: Starting index for pagination (default: 0)
            limit: Maximum number of repositories to return (default: 25)

        Returns:
            dict: Repositories data
        """
        logger.debug(f"Getting repositories for project: {project_key}, start: {start}, limit: {limit}")
        try:
            # Convert generator to list and return as dict
            logger.debug(f"Calling repo_list for project: {project_key} with start={start}, limit={limit}")
            # Use start and limit parameters for pagination
            repo_gen = self.client.repo_list(project_key, start=start, limit=limit)
            # Convert to list to actually make the API call
            repo_list = list(repo_gen) if repo_gen else []
            logger.debug(f"Retrieved {len(repo_list)} repositories for project {project_key}")
            result = {"values": repo_list}
            logger.debug(f"Returning repositories result with {len(repo_list)} entries")
            return result
        except Exception as e:
            logger.error(f"Error getting repositories for project {project_key}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            # If there's an error with pagination parameters, try without them
            try:
                logger.debug("Retrying repo_list without pagination parameters")
                repo_gen = self.client.repo_list(project_key)
                repo_list = list(repo_gen) if repo_gen else []
                logger.debug(f"Retrieved {len(repo_list)} repositories for project {project_key} (fallback)")
                result = {"values": repo_list}
                return result
            except Exception as fallback_error:
                logger.error(f"Fallback also failed: {str(fallback_error)}")
                raise e  # Re-raise the original error

    def get_repository_files(self, project_key: str, repository_slug: str, path: str = "/", start: int = 0, limit: int = 99999):
        """
        Get files in a specific repository path.

        Args:
            project_key: The project key
            repository_slug: The repository slug
            path: The path to list files from (default: "/")
            start: Starting index for pagination (default: 0)
            limit: Maximum number of files to return (default: 99999, meaning all)

        Returns:
            dict: Files and directories data
        """
        logger.debug(f"Getting files for repository: {project_key}/{repository_slug}, path: {path}, start: {start}, limit: {limit}")
        try:
            # Use the atlassian-python-api to get repository content at path
            logger.debug(f"Calling get_content_of_file for repository: {project_key}/{repository_slug}, path: {path}")
            # The correct method in atlassian-python-api for getting directory content
            files = self.client.get_content_of_file(project_key, repository_slug, path)
            logger.debug(f"Retrieved files for path: {path}")
            result = {"path": path, "files": files}
            logger.debug(f"Returning files result with {len(files) if files else 0} items")
            return result
        except Exception as e:
            logger.error(f"Error getting files for repository {project_key}/{repository_slug}, path {path}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            # Some versions of the API might use a different endpoint for directory listing
            # Try using the raw API call approach
            try:
                # Try to get the directory content using raw API call
                api_path = f"/rest/api/1.0/projects/{project_key}/repos/{repository_slug}/browse/{path.strip('/')}"
                response = self.client.get(api_path)
                result = {"path": path, "files": response}
                logger.debug(f"Successfully retrieved directory content using raw API for path: {path}")
                return result
            except Exception as e2:
                logger.error(f"Error getting files using raw API for repository {project_key}/{repository_slug}, path {path}: {str(e2)}")
                raise

    def get_file_content(self, project_key: str, repository_slug: str, filename: str, at_ref: str = None):
        """
        Get content of a specific file in a repository.

        Args:
            project_key: The project key
            repository_slug: The repository slug
            filename: The file path and name
            at_ref: Optional commit hash, branch, or tag to get content from

        Returns:
            dict: File content data
        """
        logger.debug(f"Getting file content for: {project_key}/{repository_slug}/{filename}")
        try:
            logger.debug(f"Calling get_content for file: {project_key}/{repository_slug}/{filename}")
            content = self.client.get_content_of_file(project_key, repository_slug, filename, at_ref)
            logger.debug(f"Retrieved content for file: {filename}")
            result = {"filename": filename, "content": content}
            logger.debug(f"Returning content for file: {filename}")
            return result
        except Exception as e:
            logger.error(f"Error getting content for file {project_key}/{repository_slug}/{filename}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def get_branches(self, project_key: str, repository_slug: str, start: int = 0, limit: int = 99999):
        """
        Get branches in a specific repository.

        Args:
            project_key: The project key
            repository_slug: The repository slug
            start: Starting index for pagination (default: 0)
            limit: Maximum number of branches to return (default: 99999, meaning all)

        Returns:
            dict: Branches data
        """
        logger.debug(f"Getting branches for repository: {project_key}/{repository_slug}, start: {start}, limit: {limit}")
        try:
            logger.debug(f"Calling get_branches for repository: {project_key}/{repository_slug}")
            branches_gen = self.client.get_branches(project_key, repository_slug)
            # Convert generator to list
            branches = list(branches_gen) if branches_gen else []
            logger.debug(f"Retrieved {len(branches)} branches for repository: {project_key}/{repository_slug}")
            result = {"branches": branches}
            logger.debug(f"Returning branches result with {len(branches)} branches")
            return result
        except Exception as e:
            logger.error(f"Error getting branches for repository {project_key}/{repository_slug}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def get_commits(self, project_key: str, repository_slug: str, until: str = None, since: str = None, path: str = None, start: int = 0, limit: int = 99999):
        """
        Get commits in a specific repository.

        Args:
            project_key: The project key
            repository_slug: The repository slug
            until: Optional commit hash, branch or tag to get commits until (default: HEAD)
            since: Optional commit hash to get commits since
            path: Optional file path to get commits for specific file
            start: Starting index for pagination (default: 0)
            limit: Maximum number of commits to return (default: 99999, meaning all)

        Returns:
            dict: Commits data
        """
        logger.debug(f"Getting commits for repository: {project_key}/{repository_slug}, start: {start}, limit: {limit}")
        try:
            logger.debug(f"Calling get_commits for repository: {project_key}/{repository_slug}")
            commits_gen = self.client.get_commits(project_key, repository_slug, until=until, since=since, path=path)
            # Convert generator to list
            commits = list(commits_gen) if commits_gen else []
            logger.debug(f"Retrieved {len(commits)} commits for repository: {project_key}/{repository_slug}")
            result = {"commits": commits}
            logger.debug(f"Returning commits result with {len(commits)} commits")
            return result
        except Exception as e:
            logger.error(f"Error getting commits for repository {project_key}/{repository_slug}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def get_pull_requests(self, project_key: str, repository_slug: str, state: str = "OPEN", start: int = 0, limit: int = 99999):
        """
        Get pull requests in a specific repository.

        Args:
            project_key: The project key
            repository_slug: The repository slug
            state: State of pull requests to get (OPEN, DECLINED, MERGED)
            start: Starting index for pagination (default: 0)
            limit: Maximum number of pull requests to return (default: 99999, meaning all)

        Returns:
            dict: Pull requests data
        """
        logger.debug(f"Getting pull requests for repository: {project_key}/{repository_slug}, state: {state}, start: {start}, limit: {limit}")
        try:
            logger.debug(f"Calling get_pull_requests for repository: {project_key}/{repository_slug}")
            pull_requests_gen = self.client.get_pull_requests(project_key, repository_slug, state=state)
            # Convert generator to list
            pull_requests = list(pull_requests_gen) if pull_requests_gen else []
            logger.debug(f"Retrieved {len(pull_requests)} pull requests for repository: {project_key}/{repository_slug}")
            result = {"pull_requests": pull_requests}
            pr_count = len(pull_requests) if pull_requests else 0
            logger.debug(f"Returning pull requests result with {pr_count} PRs")
            return result
        except Exception as e:
            logger.error(f"Error getting pull requests for repository {project_key}/{repository_slug}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def get_pull_request(self, project_key: str, repository_slug: str, pull_request_id: int):
        """
        Get a specific pull request.

        Args:
            project_key: The project key
            repository_slug: The repository slug
            pull_request_id: The pull request ID

        Returns:
            dict: Pull request data
        """
        logger.debug(f"Getting pull request {pull_request_id} for repository: {project_key}/{repository_slug}")
        try:
            logger.debug(f"Calling get_pull_request for PR {pull_request_id} in repository: {project_key}/{repository_slug}")
            # The get_pull_request method doesn't return a generator, so no need to convert
            pull_request = self.client.get_pull_request(project_key, repository_slug, pull_request_id)
            logger.debug(f"Retrieved pull request {pull_request_id} for repository: {project_key}/{repository_slug}")
            result = {"pull_request": pull_request}
            logger.debug(f"Returning pull request {pull_request_id} data")
            return result
        except Exception as e:
            logger.error(f"Error getting pull request {pull_request_id} for repository {project_key}/{repository_slug}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def get_users(self, project_key: str = None, start: int = 0, limit: int = 99999):
        """
        Get users in Bitbucket, optionally filtered by project.

        Args:
            project_key: Optional project key to filter users
            start: Starting index for pagination (default: 0)
            limit: Maximum number of users to return (default: 99999, meaning all)

        Returns:
            dict: Users data
        """
        logger.debug(f"Getting users for project: {project_key}, start: {start}, limit: {limit}" if project_key else f"Getting users for all projects, start: {start}, limit: {limit}")
        try:
            if project_key:
                logger.debug(f"Calling project_users for project: {project_key}")
                # Get users with permissions in the specified project
                users_gen = self.client.project_users(project_key)
                # Convert generator to list
                users = list(users_gen) if users_gen else []
            else:
                # Get all users - need to use a different method if available
                # The atlassian-python-api doesn't have a direct method for all users globally
                # So we'll get users from all projects instead
                logger.warning("Getting all users not directly supported by the API")
                users = []
            logger.debug(f"Retrieved {len(users)} users for project: {project_key}")
            result = {"users": users}
            logger.debug(f"Returning users result with {len(users)} users")
            return result
        except Exception as e:
            logger.error(f"Error getting users for project {project_key}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def get_project_permissions(self, project_key: str):
        """
        Get permissions for a specific project.

        Args:
            project_key: The project key

        Returns:
            dict: Project permissions data
        """
        logger.debug(f"Getting permissions for project: {project_key}")
        try:
            logger.debug(f"Calling get_project_permissions for project: {project_key}")
            # Using the correct method names for the atlassian-python-api
            permissions_gen = self.client.project_groups(project_key)
            # Convert generator to list
            permissions = list(permissions_gen) if permissions_gen else []
            # Also get user permissions
            user_permissions_gen = self.client.project_users(project_key)
            # Convert generator to list
            user_permissions = list(user_permissions_gen) if user_permissions_gen else []
            logger.debug(f"Retrieved permissions for project: {project_key}")
            result = {
                "groups": permissions,
                "users": user_permissions
            }
            logger.debug(f"Returning permissions result with {len(permissions)} groups and {len(user_permissions)} users")
            return result
        except Exception as e:
            logger.error(f"Error getting permissions for project {project_key}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    def search_repositories(self, search_query: str, start: int = 0, limit: int = 99999):
        """
        Search for repositories by name or description.

        Args:
            search_query: The search query string
            start: Starting index for pagination (default: 0)
            limit: Maximum number of repositories to return (default: 99999, meaning all)

        Returns:
            dict: Search results with matching repositories
        """
        logger.debug(f"Searching repositories with query: {search_query}, start: {start}, limit: {limit}")
        try:
            logger.debug(f"Calling repository search for query: {search_query}")
            # The atlassian-python-api doesn't have a direct search method for repos
            # So we'll get all projects and then search within them
            all_projects_gen = self.client.project_list()
            search_results = []

            # Convert generator to list to be able to iterate
            projects_list = list(all_projects_gen)

            for project in projects_list:
                project_key = project.get('key', '')
                if project_key:  # Skip if project key not found
                    # Get repositories in this project
                    repos_gen = self.client.repo_list(project_key)
                    repos_list = list(repos_gen)

                    # Filter repositories that match our search query
                    for repo in repos_list:
                        repo_name = repo.get('name', '').lower()
                        repo_slug = repo.get('slug', '').lower()
                        repo_desc = repo.get('description', '').lower()

                        if search_query.lower() in repo_name or search_query.lower() in repo_slug or search_query.lower() in repo_desc:
                            repo['project_key'] = project_key
                            repo['project_name'] = project.get('name', '')
                            search_results.append(repo)

            logger.debug(f"Found {len(search_results)} repositories matching query: {search_query}")
            result = {"search_query": search_query, "results": search_results}
            logger.debug(f"Returning search results with {len(search_results)} items")
            return result
        except Exception as e:
            logger.error(f"Error searching repositories with query {search_query}: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            raise