#!/usr/bin/env python3
"""
HTTP Request Simulator
A script to send HTTP GET and POST requests and display response details.
"""

import requests
import sys
import json
import argparse
from urllib.parse import urlparse


def send_request(url, method='GET', json_data=None, headers=None, timeout=10):
    """
    Send an HTTP request to the specified URL and return response details.
    
    Args:
        url (str): The URL to send the request to
        method (str): HTTP method ('GET' or 'POST')
        json_data (dict): JSON data to send with POST request
        headers (dict): Additional headers to include
        timeout (int): Request timeout in seconds
        
    Returns:
        dict: Dictionary containing response details
    """
    try:
        # Prepare request parameters
        request_kwargs = {
            'timeout': timeout,
            'headers': headers or {}
        }
        
        # Add JSON data for POST requests
        if method.upper() == 'POST' and json_data is not None:
            request_kwargs['json'] = json_data
            request_kwargs['headers']['Content-Type'] = 'application/json'
        
        # Send request based on method
        if method.upper() == 'GET':
            response = requests.get(url, **request_kwargs)
        elif method.upper() == 'POST':
            response = requests.post(url, **request_kwargs)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        # Extract response details
        result = {
            'status_code': response.status_code,
            'headers': dict(response.headers),
            'content': response.text,
            'url': response.url,
            'encoding': response.encoding,
            'content_length': len(response.content),
            'method': method.upper(),
            'request_headers': request_kwargs.get('headers', {}),
            'json_data': json_data
        }
        
        # Try to parse JSON response
        try:
            result['json_content'] = response.json()
        except (ValueError, json.JSONDecodeError):
            result['json_content'] = None
        
        return result
        
    except requests.exceptions.Timeout:
        return {
            'error': f"Request timed out after {timeout} seconds",
            'error_type': 'timeout',
            'status_code': None,
            'headers': None,
            'content': None
        }
    except requests.exceptions.ConnectionError:
        return {
            'error': "Connection error - unable to reach the server",
            'error_type': 'connection',
            'status_code': None,
            'headers': None,
            'content': None
        }
    except requests.exceptions.HTTPError as e:
        return {
            'error': f"HTTP error: {str(e)}",
            'error_type': 'http',
            'status_code': getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None,
            'headers': dict(e.response.headers) if hasattr(e, 'response') and e.response else None,
            'content': e.response.text if hasattr(e, 'response') and e.response else None
        }
    except requests.exceptions.RequestException as e:
        return {
            'error': f"Request error: {str(e)}",
            'error_type': 'request',
            'status_code': None,
            'headers': None,
            'content': None
        }
    except Exception as e:
        return {
            'error': f"Unexpected error: {str(e)}",
            'error_type': 'unexpected',
            'status_code': None,
            'headers': None,
            'content': None
        }


def print_response_details(response_data):
    """
    Print the response details in a formatted way.
    
    Args:
        response_data (dict): Dictionary containing response details
    """
    method = response_data.get('method', 'GET')
    print("=" * 60)
    print(f"HTTP {method} REQUEST RESPONSE")
    print("=" * 60)
    
    if 'error' in response_data:
        error_type = response_data.get('error_type', 'unknown')
        print(f"ERROR ({error_type.upper()}): {response_data['error']}")
        
        # Show partial response data if available
        if response_data.get('status_code'):
            print(f"Status Code: {response_data['status_code']}")
        if response_data.get('headers'):
            print("\nResponse Headers:")
            print("-" * 30)
            for header, value in response_data['headers'].items():
                print(f"{header}: {value}")
        if response_data.get('content'):
            print("\nResponse Content:")
            print("-" * 30)
            print(response_data['content'])
        return
    
    # Status Code
    status_code = response_data['status_code']
    status_indicator = "[SUCCESS]" if 200 <= status_code < 300 else "[REDIRECT]" if 300 <= status_code < 400 else "[ERROR]"
    print(f"{status_indicator} Status Code: {status_code}")
    
    # Final URL (in case of redirects)
    if response_data['url']:
        print(f"Final URL: {response_data['url']}")
    
    # Content Length
    print(f"Content Length: {response_data['content_length']} bytes")
    
    # Encoding
    if response_data['encoding']:
        print(f"Encoding: {response_data['encoding']}")
    
    # Request Headers (for POST requests)
    if response_data.get('request_headers'):
        print("\nRequest Headers:")
        print("-" * 30)
        for header, value in response_data['request_headers'].items():
            print(f"{header}: {value}")
    
    # JSON Data (for POST requests)
    if response_data.get('json_data'):
        print("\nJSON Data Sent:")
        print("-" * 30)
        print(json.dumps(response_data['json_data'], indent=2))
    
    # Response Headers
    print("\nResponse Headers:")
    print("-" * 30)
    if response_data['headers']:
        for header, value in response_data['headers'].items():
            print(f"{header}: {value}")
    else:
        print("No headers received")
    
    # JSON Response (if available)
    if response_data.get('json_content'):
        print("\nJSON Response:")
        print("-" * 30)
        print(json.dumps(response_data['json_content'], indent=2))
    else:
        # Regular Content
        print("\nResponse Content:")
        print("-" * 30)
        content = response_data['content']
        if content:
            # Limit content display to first 1000 characters for readability
            if len(content) > 1000:
                print(content[:1000])
                print(f"\n... (truncated, showing first 1000 of {len(content)} characters)")
            else:
                print(content)
        else:
            print("No content received")


def parse_json_data(json_string):
    """
    Parse JSON string into Python object.
    
    Args:
        json_string (str): JSON string to parse
        
    Returns:
        dict: Parsed JSON data
        
    Raises:
        ValueError: If JSON string is invalid
    """
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}")


def main():
    """Main function to handle command line arguments and execute the request."""
    parser = argparse.ArgumentParser(
        description="HTTP Request Simulator - Send GET and POST requests",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # GET request
  python http_request_simulator.py https://httpbin.org/get
  
  # POST request with JSON data
  python http_request_simulator.py -m POST -j '{"name": "John", "age": 30}' https://httpbin.org/post
  
  # POST request with custom headers
  python http_request_simulator.py -m POST -j '{"key": "value"}' -H "Authorization: Bearer token" https://api.example.com/data
  
  # GET request with custom timeout
  python http_request_simulator.py -t 30 https://slow-api.example.com
        """
    )
    
    parser.add_argument('url', help='URL to send the request to')
    parser.add_argument('-m', '--method', choices=['GET', 'POST'], default='GET',
                       help='HTTP method to use (default: GET)')
    parser.add_argument('-j', '--json', type=str,
                       help='JSON data to send with POST request')
    parser.add_argument('-H', '--header', action='append', dest='headers',
                       help='Custom headers (format: "Key: Value")')
    parser.add_argument('-t', '--timeout', type=int, default=10,
                       help='Request timeout in seconds (default: 10)')
    
    args = parser.parse_args()
    
    # Basic URL validation
    try:
        parsed_url = urlparse(args.url)
        if not parsed_url.scheme or not parsed_url.netloc:
            raise ValueError("Invalid URL format")
    except Exception as e:
        print(f"Invalid URL: {e}")
        sys.exit(1)
    
    # Parse JSON data if provided
    json_data = None
    if args.json:
        try:
            json_data = parse_json_data(args.json)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
    
    # Parse custom headers
    headers = {}
    if args.headers:
        for header in args.headers:
            try:
                key, value = header.split(':', 1)
                headers[key.strip()] = value.strip()
            except ValueError:
                print(f"Invalid header format: {header}")
                print("Headers should be in format 'Key: Value'")
                sys.exit(1)
    
    # Validate method and JSON data combination
    if args.method == 'POST' and json_data is None:
        print("Warning: POST request without JSON data")
    elif args.method == 'GET' and json_data is not None:
        print("Warning: JSON data provided for GET request (will be ignored)")
        json_data = None
    
    print(f"Sending {args.method} request to: {args.url}")
    if json_data:
        print(f"JSON data: {json.dumps(json_data, indent=2)}")
    if headers:
        print(f"Custom headers: {headers}")
    print("Please wait...")
    
    # Send request and get response
    response_data = send_request(
        url=args.url,
        method=args.method,
        json_data=json_data,
        headers=headers,
        timeout=args.timeout
    )
    
    # Print response details
    print_response_details(response_data)


if __name__ == "__main__":
    main()
