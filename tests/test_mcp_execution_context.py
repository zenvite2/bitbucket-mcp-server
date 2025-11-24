#!/usr/bin/env python3
"""
Test to simulate MCP tool execution context and check for issues
"""

import sys
import os
import logging
import traceback

# Add the src directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from bitbucket_client import BitbucketClient
from config import settings


def simulate_tool_call():
    """Simulate executing a tool function in MCP context"""
    print("=== Simulating Tool Execution Context ===")
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)
    
    # Create handler to output to console
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    logger.info("get_projects tool called")
    try:
        logger.debug("Creating Bitbucket client for projects retrieval")
        bitbucket_url = settings.bitbucket_url
        username = settings.bitbucket_username
        password = settings.bitbucket_password
        token = settings.bitbucket_token

        logger.debug(f"Bitbucket URL: {bitbucket_url}")
        logger.debug(f"Username set: {bool(username)}")
        logger.debug(f"Password set: {bool(password)}")
        logger.debug(f"Token set: {bool(token)}")

        # Initialize Bitbucket client (same as get_projects tool)
        bitbucket_client = BitbucketClient(
            url=bitbucket_url,
            username=username or "",
            password=password or "",
            token=token or ""
        )
        logger.debug("Bitbucket client created successfully")
        
        logger.debug("Retrieving projects")
        projects = bitbucket_client.get_projects()
        logger.debug(f"Raw projects response: {projects}")
        project_count = len(projects.get("values", []))
        logger.info(f"Retrieved {project_count} projects")
        
        print(f"SUCCESS: Retrieved {project_count} projects")
        print(f"Project example: {projects.get('values', [{}])[0] if projects.get('values') else 'No projects'}")
        return {
            "count": project_count,
            "projects": projects.get("values", [])[:10]  # Limit to first 10
        }
    except Exception as e:
        logger.error(f"Error in get_projects: {str(e)}")
        logger.error(traceback.format_exc())
        print(f"ERROR: {str(e)}")
        return {
            "error": f"Error fetching projects: {str(e)}",
            "traceback": traceback.format_exc()
        }


def test_multiple_instantiations():
    """Test creating multiple BitbucketClient instances to simulate repeated tool calls"""
    print("\n=== Testing Multiple Client Instantiations ===")
    
    results = []
    for i in range(3):
        print(f"Creating client instance #{i+1}")
        try:
            bitbucket_client = BitbucketClient(
                url=settings.bitbucket_url,
                username=settings.bitbucket_username or "",
                password=settings.bitbucket_password or "",
                token=settings.bitbucket_token or ""
            )
            
            connected = bitbucket_client.check_connection()
            print(f"Instance #{i+1} connection: {connected}")
            
            if connected:
                projects = bitbucket_client.get_projects()
                project_count = len(projects.get("values", []))
                print(f"Instance #{i+1} projects count: {project_count}")
                results.append(project_count)
            else:
                print(f"Instance #{i+1} failed to connect")
                results.append(0)
                
        except Exception as e:
            print(f"Instance #{i+1} error: {str(e)}")
            results.append(-1)
    
    return results


def test_session_reuse():
    """Test reusing a single client instance (alternative approach)"""
    print("\n=== Testing Single Client Instance Reuse ===")
    
    try:
        # Create one client and reuse it
        bitbucket_client = BitbucketClient(
            url=settings.bitbucket_url,
            username=settings.bitbucket_username or "",
            password=settings.bitbucket_password or "",
            token=settings.bitbucket_token or ""
        )
        
        for i in range(3):
            print(f"Using client for call #{i+1}")
            connected = bitbucket_client.check_connection()
            print(f"Call #{i+1} connection: {connected}")
            
            if connected:
                projects = bitbucket_client.get_projects()
                project_count = len(projects.get("values", []))
                print(f"Call #{i+1} projects count: {project_count}")
            else:
                print(f"Call #{i+1} failed to connect")
                
    except Exception as e:
        print(f"Error with client reuse: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("Testing MCP execution context issues\n")
    
    # Test the tool function simulation
    result = simulate_tool_call()
    
    # Test multiple instantiations
    multi_results = test_multiple_instantiations()
    
    # Test client reuse
    test_session_reuse()
    
    print(f"\n=== Summary ===")
    print(f"Single call result: {result}")
    print(f"Multiple instantiation results: {multi_results}")