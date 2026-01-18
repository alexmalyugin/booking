"""Configuration management using environment variables."""

import os
from pathlib import Path


def load_env_file(env_file='.env'):
    """Load environment variables from .env file.
    
    Reads KEY=VALUE pairs from .env file and sets them in os.environ.
    Skips comments (lines starting with #) and empty lines.
    Existing environment variables take precedence (not overwritten).
    
    Args:
        env_file: Path to .env file (default: '.env')
    """
    env_path = Path(env_file)
    if not env_path.exists():
        return
    
    try:
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                # Parse KEY=VALUE
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Remove quotes if present
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    
                    # Only set if not already in environment (env vars take precedence)
                    if key and key not in os.environ:
                        os.environ[key] = value
    except (IOError, OSError) as e:
        # Silently ignore file read errors (file might be inaccessible)
        pass


# Load .env file on module import
load_env_file()


def get_db_config():
    """Get database configuration from environment variables.
    
    Returns:
        dict: Dictionary containing database configuration with keys:
            - host: Database host (default: 'localhost')
            - port: Database port (default: 5432)
            - dbname: Database name (default: 'booking')
            - user: Database user (default: 'booking_manager')
            - password: Database password (default: '')
    """
    return {
        'host': os.environ.get('DB_HOST', 'localhost'),
        'port': int(os.environ.get('DB_PORT', '5432')),
        'dbname': os.environ.get('DB_NAME', 'booking'),
        'user': os.environ.get('DB_USER', 'booking_manager'),
        'password': os.environ.get('DB_PASSWORD', '')
    }


def build_dsn():
    """Build a psycopg2 DSN connection string from environment variables.
    
    Returns:
        str: PostgreSQL connection string in format:
            host=... port=... dbname=... user=... password=...
    """
    config = get_db_config()
    return (
        f"host={config['host']} "
        f"port={config['port']} "
        f"dbname={config['dbname']} "
        f"user={config['user']} "
        f"password={config['password']}"
    )
