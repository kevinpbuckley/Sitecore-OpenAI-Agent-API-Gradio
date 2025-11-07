"""
Simple OpenAPI-based tool generator for Sitecore API

This module creates LangChain tools from the Sitecore OpenAPI spec
with proper JWT authentication.
"""

import json
import yaml
import time
import logging
import requests
import os
from pathlib import Path
from typing import List, Optional, Any, Dict
from langchain_core.tools import tool
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Default spec URL
SITECORE_SPEC_URL = "https://api-docs.sitecore.com/_spec/ai-capabilities/agent-api/index.json?download"
DEFAULT_SPEC_PATH = "index.json"
CACHED_SPEC_PATH = ".cache/index.json"

@dataclass
class SitecoreAuth:
    """Authentication configuration for Sitecore API"""
    client_id: str
    client_secret: str
    base_url: str = "https://edge-platform.sitecorecloud.io/stream/ai-agent-api"
    auth_url: str = "https://auth.sitecorecloud.io/oauth/token"
    audience: str = "https://api.sitecorecloud.io"
    
    def __post_init__(self):
        """Initialize authentication state"""
        self._access_token: Optional[str] = None
        self._token_expires_at: float = 0.0
    
    def get_token(self) -> str:
        """Get valid access token, refreshing if needed"""
        if not self._access_token or time.time() >= self._token_expires_at:
            self._authenticate()
        return self._access_token
    
    def _authenticate(self) -> None:
        """Authenticate and get JWT token"""
        try:
            data = {
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'grant_type': 'client_credentials',
                'audience': self.audience
            }
            
            response = requests.post(
                self.auth_url,
                data=data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'}
            )
            response.raise_for_status()
            
            token_data = response.json()
            self._access_token = token_data['access_token']
            self._token_expires_at = time.time() + (token_data.get('expires_in', 86400) - 3600)
            
            logger.info("Successfully authenticated with Sitecore")
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise
    
    def make_request(self, method: str, path: str, **kwargs) -> Any:
        """Make authenticated API request"""
        url = f"{self.base_url}{path}"
        headers = {
            'Authorization': f'Bearer {self.get_token()}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Merge with any provided headers
        if 'headers' in kwargs:
            headers.update(kwargs['headers'])
        kwargs['headers'] = headers
        
        # Debug logging
        logger.debug(f"Making {method} request to {url}")
        if 'json' in kwargs:
            logger.debug(f"Request body: {json.dumps(kwargs['json'], indent=2)}")
        
        try:
            response = requests.request(method, url, **kwargs)
            response.raise_for_status()
            
            # Try to return JSON if possible
            try:
                return response.json()
            except:
                return response.text
                
        except requests.exceptions.HTTPError as e:
            logger.error(f"API request failed: {e}")
            logger.error(f"Response: {e.response.text if e.response else 'No response'}")
            raise
        except Exception as e:
            logger.error(f"Request error: {e}")
            raise


def download_spec(url: str = SITECORE_SPEC_URL, cache_path: str = CACHED_SPEC_PATH) -> str:
    """Download OpenAPI spec from Sitecore and cache it locally
    
    Args:
        url: URL to download the spec from
        cache_path: Path to cache the downloaded spec
        
    Returns:
        Path to the downloaded/cached spec file
    """
    try:
        # Create cache directory if it doesn't exist
        cache_dir = os.path.dirname(cache_path)
        if cache_dir:
            os.makedirs(cache_dir, exist_ok=True)
        
        logger.info(f"Downloading OpenAPI spec from {url}...")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Save to cache
        with open(cache_path, 'w') as f:
            f.write(response.text)
        
        logger.info(f"OpenAPI spec downloaded and cached to {cache_path}")
        return cache_path
        
    except Exception as e:
        logger.warning(f"Failed to download spec: {e}")
        raise


def get_spec_path(auto_update: bool = False, use_cached: bool = True) -> str:
    """Get the path to the OpenAPI spec, optionally downloading latest version
    
    Args:
        auto_update: If True, download the latest spec from Sitecore
        use_cached: If True and cached spec exists, use it (unless auto_update=True)
        
    Returns:
        Path to the spec file to use
    """
    # If auto-update is requested, always download
    if auto_update:
        try:
            return download_spec()
        except Exception as e:
            logger.warning(f"Auto-update failed, falling back to bundled spec: {e}")
            return DEFAULT_SPEC_PATH
    
    # If cached version exists and we're allowed to use it, use it
    if use_cached and os.path.exists(CACHED_SPEC_PATH):
        logger.info(f"Using cached OpenAPI spec from {CACHED_SPEC_PATH}")
        return CACHED_SPEC_PATH
    
    # Check if bundled spec exists
    if os.path.exists(DEFAULT_SPEC_PATH):
        logger.info(f"Using bundled OpenAPI spec from {DEFAULT_SPEC_PATH}")
        return DEFAULT_SPEC_PATH
    
    # Last resort: try to download
    logger.info("No spec file found, attempting to download...")
    try:
        return download_spec()
    except Exception as e:
        raise FileNotFoundError(f"Could not find or download OpenAPI spec: {e}")


def create_sitecore_tools(spec_path: str = None, auth: SitecoreAuth = None, use_yaml: bool = False, auto_update: bool = False) -> List:
    """Create tools from OpenAPI spec
    
    Args:
        spec_path: Path to the OpenAPI spec file (JSON or YAML). If None, will auto-detect.
        auth: Sitecore authentication configuration
        use_yaml: Whether to load spec as YAML (default: False for JSON)
        auto_update: If True, download the latest spec from Sitecore (default: False)
        
    Returns:
        List of LangChain tools
    """
    from pydantic import BaseModel, Field, create_model
    from typing import Optional
    
    # Get the spec path (auto-detect if not provided)
    if spec_path is None:
        spec_path = get_spec_path(auto_update=auto_update)
    
    # Load the spec
    with open(spec_path, 'r') as f:
        if use_yaml:
            spec_data = yaml.safe_load(f)
        else:
            spec_data = json.load(f)
    
    tools = []
    
    # Iterate through all paths and operations
    for path, path_item in spec_data.get('paths', {}).items():
        for method, operation in path_item.items():
            if method.lower() not in ['get', 'post', 'put', 'patch', 'delete']:
                continue
                
            operation_id = operation.get('operationId', f"{method}_{path.replace('/', '_')}")
            summary = operation.get('summary', f"{method.upper()} {path}")
            description = operation.get('description', summary)
            
            # Extract parameters from the operation
            params = operation.get('parameters', [])
            request_body = operation.get('requestBody', {})
            
            # Build parameter definitions for the tool
            param_fields = {}
            path_params = []
            
            # Process path and query parameters
            for param in params:
                param_name = param.get('name')
                param_desc = param.get('description', '')
                param_required = param.get('required', False)
                param_in = param.get('in', 'query')
                
                if param_in == 'path':
                    path_params.append(param_name)
                
                # Determine type
                param_schema = param.get('schema', {})
                param_type = param_schema.get('type', 'string')
                
                python_type = str
                if param_type == 'integer':
                    python_type = int
                elif param_type == 'boolean':
                    python_type = bool
                elif param_type == 'number':
                    python_type = float
                
                if param_required:
                    param_fields[param_name] = (python_type, Field(description=param_desc))
                else:
                    param_fields[param_name] = (Optional[python_type], Field(None, description=param_desc))
            
            # Process request body if present
            if request_body:
                content = request_body.get('content', {})
                json_content = content.get('application/json', {})
                schema = json_content.get('schema', {})
                
                # Check if it's a reference
                if '$ref' in schema:
                    # For now, just accept any dict as body
                    param_fields['body'] = (Optional[Dict[str, Any]], Field(None, description="Request body"))
                elif schema.get('type') == 'object':
                    properties = schema.get('properties', {})
                    required_props = schema.get('required', [])
                    
                    # Add each property as a parameter
                    for prop_name, prop_schema in properties.items():
                        prop_type = prop_schema.get('type', 'string')
                        prop_desc = prop_schema.get('description', '')
                        
                        python_type = str
                        if prop_type == 'integer':
                            python_type = int
                        elif prop_type == 'boolean':
                            python_type = bool
                        elif prop_type == 'number':
                            python_type = float
                        elif prop_type == 'object':
                            python_type = Dict[str, Any]
                        elif prop_type == 'array':
                            python_type = list
                        
                        if prop_name in required_props:
                            param_fields[prop_name] = (python_type, Field(description=prop_desc))
                        else:
                            param_fields[prop_name] = (Optional[python_type], Field(None, description=prop_desc))
            
            # Create a Pydantic model for the parameters
            if param_fields:
                ParamsModel = create_model(
                    f"{operation_id}_params",
                    **param_fields
                )
            else:
                ParamsModel = None
            
            # Create a tool function for this operation
            def create_tool_func(op_path, op_method, op_id, op_path_params, op_params_model):
                def tool_func(**kwargs) -> str:
                    """Generated tool function"""
                    # Extract path parameters and replace in path
                    actual_path = op_path
                    for param_name in op_path_params:
                        if param_name in kwargs:
                            placeholder = f"{{{param_name}}}"
                            actual_path = actual_path.replace(placeholder, str(kwargs[param_name]))
                            del kwargs[param_name]
                    
                    # Separate query params and body
                    query_params = {}
                    body_data = None
                    
                    # If POST/PUT/PATCH, remaining params become the body
                    if op_method.lower() in ['post', 'put', 'patch']:
                        if 'body' in kwargs:
                            body_data = kwargs.pop('body')
                        elif kwargs:
                            body_data = kwargs
                            kwargs = {}
                    
                    # Remaining kwargs are query parameters
                    if kwargs:
                        query_params = kwargs
                    
                    # Make the request
                    request_kwargs = {}
                    if query_params:
                        request_kwargs['params'] = query_params
                    if body_data:
                        request_kwargs['json'] = body_data
                    
                    result = auth.make_request(op_method.upper(), actual_path, **request_kwargs)
                    return json.dumps(result) if isinstance(result, (dict, list)) else str(result)
                
                return tool_func
            
            # Create the tool with proper metadata
            tool_func = create_tool_func(path, method, operation_id, path_params, ParamsModel)
            tool_func.__name__ = operation_id.replace('-', '_')
            tool_func.__doc__ = f"{summary}\n\n{description}"
            
            # Use LangChain's @tool decorator with args_schema
            if ParamsModel:
                lang_tool = tool(args_schema=ParamsModel)(tool_func)
            else:
                lang_tool = tool(tool_func)
            
            lang_tool.name = operation_id.replace('-', '_')
            lang_tool.description = f"{summary}: {description}"
            
            tools.append(lang_tool)
    
    logger.info(f"Created {len(tools)} tools from OpenAPI spec")
    return tools
