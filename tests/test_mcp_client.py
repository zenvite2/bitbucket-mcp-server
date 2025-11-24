#!/usr/bin/env python3
"""
Test script to check Bitbucket client behavior using the same initialization as main.py
"""

import sys
import os

# Add the src directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from bitbucket_client import BitbucketClient
from config import settings


def test_mcp_client():
    """Test the Bitbucket client using the same initialization as main.py"""
    print("Testing Bitbucket client with MCP-style initialization")
    
    # Get Bitbucket configuration from settings (same as main.py)
    bitbucket_url = settings.bitbucket_url
    username = settings.bitbucket_username
    password = settings.bitbucket_password
    token = settings.bitbucket_token

    # Initialize Bitbucket client (same as main.py)
    bitbucket_client = BitbucketClient(
        url=bitbucket_url,
        username=username or "",
        password=password or "",
        token=token or ""
    )
    
    # Test connection
    try:
        connected = bitbucket_client.check_connection()
        if connected:
            print("✓ Successfully connected to Bitbucket Server")
        else:
            print("✗ Failed to connect to Bitbucket Server")
            return False
    except Exception as e:
        print(f"✗ Error connecting to Bitbucket Server: {e}")
        return False
    
    # Test getting projects
    try:
        print("\nFetching projects...")
        projects = bitbucket_client.get_projects()
        project_count = len(projects.get('values', []))
        print(f"✓ Successfully fetched {project_count} projects")
        
        # Display first few projects
        project_list = projects.get('values', [])
        if project_list:
            print("First 3 projects:")
            for i, project in enumerate(project_list[:3]):
                print(f"  {i+1}. {project.get('name', 'N/A')} ({project.get('key', 'N/A')})")
            
            # Test getting repositories from the first project
            first_project_key = project_list[0].get('key')
            if first_project_key:
                print(f"\nFetching repositories for project: {first_project_key}")
                repos = bitbucket_client.get_repositories(first_project_key)
                repo_count = len(repos.get('values', []))
                print(f"✓ Successfully fetched {repo_count} repositories")
                
                # Display first few repositories
                repo_list = repos.get('values', [])
                if repo_list:
                    print("First 3 repositories:")
                    for i, repo in enumerate(repo_list[:3]):
                        print(f"  {i+1}. {repo.get('name', 'N/A')} ({repo.get('slug', 'N/A')})")
    except Exception as e:
        print(f"✗ Error fetching projects/repositories: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    result = test_mcp_client()
    sys.exit(0 if result else 1)