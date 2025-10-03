# HTTP-Request-Simulator
A script to send HTTP GET and POST requests and display response details.

Installation:

```bash
pip install requests
```
Basic GET Request:

```bash
python http_request_simulator.py https://httpbin.org/get
```

POST Request with JSON Data:

```bash
python http_request_simulator.py -m POST -j "{\"name\": \"John\", \"age\": 30}" https://httpbin.org/post
```

POST with Custom Headers:
```bash
python http_request_simulator.py -m POST -j "{\"key\": \"value\"}" -H "Authorization: Bearer token" https://httpbin.org/post
```

Command Line Options:

- `url` - URL to send request to (required)
- `-m, --method` - HTTP method: GET or POST (default: GET)
- `-j, --json` - JSON data for POST requests
- `-H, --header` - Custom headers (format: "Key: Value")
- `-t, --timeout` - Request timeout in seconds (default: 10)

Output:

The script displays status codes with indicators:
- **[SUCCESS]** for 200-299 status codes
- **[REDIRECT]** for 300-399 status codes  
- **[ERROR]** for 400+ status codes
