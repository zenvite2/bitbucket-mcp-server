#!/usr/bin/env python3
"""
Simple test script to check connection to Bitbucket Server.
"""

import sys
import os

# Add src to path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from bitbucket_client import BitbucketClient


def test_connection():
    """Test the connection to Bitbucket Server."""
    print("Testing connection to Bitbucket Server at http://bitbucket.digital.vn")
    
    # Create client with credentials
    client = BitbucketClient("http://bitbucket.digital.vn", "viettq32", "Tqv@@@4302")
    
    # Test connection
    try:
        connected = client.check_connection()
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
        projects = client.get_projects()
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
                repos = client.get_repositories(first_project_key)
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
    result = test_connection()
    sys.exit(0 if result else 1)