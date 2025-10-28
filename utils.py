# utils.py
import os
from dotenv import load_dotenv

load_dotenv()

def get_env_variable(key, default=None):
    """
    Get environment variable with optional default value.
    
    Args:
        key: The environment variable name
        default: Default value if environment variable is not found
    
    Returns:
        The environment variable value or default
    
    Raises:
        ValueError: If no default provided and environment variable not found
    """
    value = os.getenv(key)
    
    if value is not None:
        return value
    elif default is not None:
        return default
    else:
        raise ValueError(f"{key} not found in environment variables and no default provided")