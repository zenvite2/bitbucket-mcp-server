#!/usr/bin/env python3
"""
Comprehensive test to compare Bitbucket client behavior in different contexts
"""

import sys
import os

# Add the src directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from bitbucket_client import BitbucketClient
from config import settings


def test_direct_initialization():
    """Test Bitbucket client with direct initialization (like in test_connection.py)"""
    print("=== Testing Direct Initialization ===")
    client = BitbucketClient("http://bitbucket.digital.vn", "viettq32", "Tqv@@@4302")
    
    try:
        connected = client.check_connection()
        print(f"Connection status: {connected}")
        
        if connected:
            projects = client.get_projects()
            print(f"Projects count: {len(projects.get('values', []))}")
            
            if projects.get('values'):
                first_project_key = projects['values'][0].get('key')
                print(f"First project key: {first_project_key}")
                
                if first_project_key:
                    repos = client.get_repositories(first_project_key)
                    print(f"Repositories count: {len(repos.get('values', []))}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_settings_initialization():
    """Test Bitbucket client with settings initialization (like in main.py)"""
    print("\n=== Testing Settings Initialization ===")
    
    # Get Bitbucket configuration from settings (same as main.py)
    bitbucket_url = settings.bitbucket_url
    username = settings.bitbucket_username
    password = settings.bitbucket_password
    token = settings.bitbucket_token

    # Initialize Bitbucket client (same as main.py)
    client = BitbucketClient(
        url=bitbucket_url,
        username=username or "",
        password=password or "",
        token=token or ""
    )
    
    try:
        connected = client.check_connection()
        print(f"Connection status: {connected}")
        
        if connected:
            projects = client.get_projects()
            print(f"Projects count: {len(projects.get('values', []))}")
            
            if projects.get('values'):
                first_project_key = projects['values'][0].get('key')
                print(f"First project key: {first_project_key}")
                
                if first_project_key:
                    repos = client.get_repositories(first_project_key)
                    print(f"Repositories count: {len(repos.get('values', []))}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_mcp_style_initialization():
    """Test Bitbucket client with exact same initialization as in main.py"""
    print("\n=== Testing MCP Style Initialization ===")
    
    # This is exactly how it's done in main.py
    bitbucket_url = settings.bitbucket_url
    username = settings.bitbucket_username
    password = settings.bitbucket_password
    token = settings.bitbucket_token

    bitbucket_client = BitbucketClient(
        url=bitbucket_url,
        username=username or "",
        password=password or "",
        token=token or ""
    )
    
    try:
        connected = bitbucket_client.check_connection()
        print(f"Connection status: {connected}")
        
        if connected:
            projects = bitbucket_client.get_projects()
            print(f"Projects count: {len(projects.get('values', []))}")
            
            if projects.get('values'):
                first_project_key = projects['values'][0].get('key')
                print(f"First project key: {first_project_key}")
                
                if first_project_key:
                    repos = bitbucket_client.get_repositories(first_project_key)
                    print(f"Repositories count: {len(repos.get('values', []))}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("Comparing Bitbucket client behavior in different contexts\n")
    
    result1 = test_direct_initialization()
    result2 = test_settings_initialization()
    result3 = test_mcp_style_initialization()
    
    print(f"\n=== Results ===")
    print(f"Direct initialization: {'PASS' if result1 else 'FAIL'}")
    print(f"Settings initialization: {'PASS' if result2 else 'FAIL'}")
    print(f"MCP style initialization: {'PASS' if result3 else 'FAIL'}")