import json
import httpx

# Store the original send method
original_send = httpx.Client.send

def logged_send(self, request, **kwargs):
    """Wrapper around httpx.Client.send to log requests"""
    print("\n=== HTTP REQUEST ===")
    print(f"Method: {request.method}")
    print(f"URL: {request.url}")
    print(f"Headers: {dict(request.headers)}")
    if request.content:
        try:
            # Try to parse as JSON for better readability
            content_json = json.loads(request.content.decode('utf-8'))
            print(f"Body (JSON): {json.dumps(content_json, indent=2, ensure_ascii=False)}")
        except:
            # If not JSON, print as-is
            print(f"Body (raw): {request.content.decode('utf-8')}")
    print("=" * 20)
    
    # Send the actual request
    response = original_send(self, request, **kwargs)
    
    # Log the response (handle streaming responses)
    print(f"=== HTTP RESPONSE ===")
    print(f"Status: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    # For streaming responses, we can't read the content without consuming the stream
    # So we'll just note that it's a streaming response
    if response.headers.get('transfer-encoding') == 'chunked':
        print("Body: Streaming response (content not captured to avoid consuming stream)")
    else:
        try:
            response_json = response.json()
            print(f"Body (JSON): {json.dumps(response_json, indent=2, ensure_ascii=False)}")
        except:
            print(f"Body (raw): {response.text}")
    print("=" * 21)
    print()
    
    return response

# Apply monkey patching
httpx.Client.send = logged_send