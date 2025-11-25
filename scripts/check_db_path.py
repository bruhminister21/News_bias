"""
Database Path Verification Script
Validates and ensures the correct database path and instance directory setup.
"""

import os
import sys
from pathlib import Path

def check_db_path():
    """
    Verify and create the database directory structure if needed.
    Returns the correct database path.
    """
    # Get the root directory of the project
    root_dir = Path(__file__).parent.parent.absolute()
    
    # Define the instance directory path
    instance_dir = root_dir / 'instance'
    
    # Create instance directory if it doesn't exist
    instance_dir.mkdir(exist_ok=True)
    
    # Define database file path
    db_file = instance_dir / 'news_analysis.db'
    
    print(f"Project Root: {root_dir}")
    print(f"Instance Directory: {instance_dir}")
    print(f"Database Path: {db_file}")
    
    return str(db_file)

if __name__ == "__main__":
    db_path = check_db_path()
    print(f"\nDatabase path is ready: {db_path}")
    sys.exit(0 if Path(db_path).parent.exists() else 1)
