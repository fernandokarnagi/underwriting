import json
import os
import logging
from functools import wraps
from typing import Callable

logger = logging.getLogger()
logger.setLevel("INFO")

def load_toolspec_from_file(func: Callable) -> Callable:
    """
    Decorator that loads a tool specification from an external JSON file and attaches
    it to both the wrapper function and original function.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    
    tool_name = func.__name__
    # Look for schemas in the tools/schemas directory
    tools_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'tools')
    schema_path = os.path.join(tools_dir, 'schemas', f'{tool_name}.json')
    
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_data = json.load(f)
            
            # Attach to both the wrapper and the original function
            wrapper.TOOL_SPEC = schema_data
            func.TOOL_SPEC = schema_data
            
            logger.info(f"Loaded tool spec for {tool_name} from {schema_path}")
    except FileNotFoundError:
        logger.error(f"Tool spec file not found: {schema_path}")
        raise
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in tool spec file: {schema_path}")
        raise
    except Exception as e:
        logger.error(f"Error loading tool spec for {tool_name}: {str(e)}")
        raise
        
    return wrapper
