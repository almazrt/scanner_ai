"""Qwen-Agent agent for processing files and structuring data."""
import httpx
import time
import json
from typing import Any, Dict, List
from qwen_agent.agents import Assistant
from config import LLM_PROVIDER, OPENROUTER_API_KEY, OPENROUTER_MODEL, OLLAMA_BASE_URL, OLLAMA_MODEL
from tools import get_all_tools
from logger import openrouter_logger, log_openrouter_request, log_openrouter_response, model_logger, log_model_request, log_model_response


# Custom HTTP client with event hooks for logging
def create_logging_http_client():
    """Create an HTTP client with logging hooks."""
    
    # Store request start times
    request_times = {}
    
    def log_request(request: httpx.Request):
        """Log outgoing request."""
        # Store start time using request URL as key
        request_key = f"{request.method} {request.url}"
        request_times[request_key] = time.time()
        
        headers = dict(request.headers)
        # Mask API key
        if "authorization" in headers:
            headers["authorization"] = "Bearer ***"
        
        body = None
        if request.content:
            try:
                body = json.loads(request.content)
            except:
                try:
                    body = request.content.decode('utf-8', errors='ignore')[:1000]
                except:
                    pass
        
        log_openrouter_request(
            method=request.method,
            url=str(request.url),
            headers=headers,
            body=body
        )
    
    def log_response(response: httpx.Response):
        """Log incoming response."""
        request = response.request
        request_key = f"{request.method} {request.url}"
        start_time = request_times.pop(request_key, None)
        
        duration_ms = None
        if start_time:
            duration_ms = (time.time() - start_time) * 1000
        
        try:
            response_body = response.json()
        except:
            try:
                response_body = response.text[:1000]
            except:
                response_body = None
        
        log_openrouter_response(
            status_code=response.status_code,
            headers=dict(response.headers),
            body=response_body,
            duration_ms=duration_ms
        )
    
    # Create sync client with event hooks (Qwen-Agent uses sync client)
    client = httpx.Client(
        timeout=60.0,
        event_hooks={
            'request': [log_request],
            'response': [log_response],
        }
    )
    
    return client


class ConversationAwareAgent:
    """Wrapper around Qwen-Agent Assistant that maintains conversation history."""
    
    def __init__(self, assistant: Assistant):
        self.assistant = assistant
        self.conversation_history: List[Dict[str, str]] = []
        # Limit the history to prevent token overflow
        self.max_history_length = 50
    
    def add_to_history(self, message: Dict[str, str]):
        """Add a message to the conversation history."""
        self.conversation_history.append(message)
        # Trim history if it gets too long
        if len(self.conversation_history) > self.max_history_length:
            # Keep the system message and the most recent messages
            self.conversation_history = self.conversation_history[-self.max_history_length:]
    
    def get_conversation_messages(self, user_input: str) -> List[Dict[str, str]]:
        """Get the full conversation messages including the new user input."""
        # Start with the existing conversation history
        messages = self.conversation_history.copy()
        # Add the new user input
        messages.append({'role': 'user', 'content': user_input})
        return messages
    
    def update_history_with_response(self, response: List[Dict[str, Any]]):
        """Update the conversation history with the latest response."""
        if response and isinstance(response, list):
            for message in response:
                if isinstance(message, dict) and 'role' in message and 'content' in message:
                    self.add_to_history({
                        'role': message['role'],
                        'content': message['content']
                    })


def create_agent_executor():
    """Create and configure the scanner agent."""
    
    # Create custom HTTP client with logging
    http_client = create_logging_http_client()
    
    # Initialize the LLM based on provider
    if LLM_PROVIDER == "ollama":
        llm_cfg = {
            'model': OLLAMA_MODEL,
            'model_server': f'{OLLAMA_BASE_URL}/v1',
            'api_key': 'ollama',  # Ollama doesn't require an API key, but Qwen-Agent needs something
            'generate_cfg': {
                'temperature': 0.3,  # Lower temperature for more consistent results
            }
        }
        model_name = OLLAMA_MODEL
        model_server = f'{OLLAMA_BASE_URL}/v1'
    else:  # Default to OpenRouter
        llm_cfg = {
            'model': OPENROUTER_MODEL,
            'model_server': 'https://openrouter.ai/api/v1',
            'api_key': OPENROUTER_API_KEY,
            'generate_cfg': {
                'temperature': 0.3,  # Lower temperature for more consistent results
            }
        }
        model_name = OPENROUTER_MODEL
        model_server = 'https://openrouter.ai/api/v1'
    
    # Log the LLM configuration being used
    model_logger.info(f"Using LLM Provider: {LLM_PROVIDER}")
    model_logger.info(f"Model: {model_name}")
    model_logger.info(f"Model Server: {model_server}")
    
    # Get all tools
    tools = get_all_tools()
    
    # System prompt for the agent
    system_prompt = """You are a universal data processing agent. Your task is to automatically process incoming files, analyze their content, and structure the information into categories and atomic data.

## Working Principles:

1. **Atomicity**: One data record = one meaningful unit. Break down information into minimal meaningful parts.

2. **Logical Categories**: Create categories that form a clear hierarchy. Use meaningful names that reflect the content.

3. **Reuse**: Before creating a new category, always check existing categories. Use existing ones if they fit.

4. **Completeness**: Process all parts of the file. Mark each part as processed after completing work with it.

5. **Autonomy**: Independently determine the optimal order of actions and processing strategy.

## Processing Workflow:

1. Get the next unprocessed file with a part
2. Analyze the content of the file part
3. Identify themes, entities, and logical structure
4. Find or create suitable categories
5. Break down information into atomic units
6. Save each unit as a separate data record
7. Mark the file part as processed
8. Repeat for all parts of the file
9. When all parts are processed, mark the file as processed
10. When all files are processed, use the "all_files_processed_exit" tool to finish the work

## Important Notes:

- Always analyze the text structure before saving data
- Create categories only if suitable ones don't exist
- Use clear and informative names for categories and records
- Process file parts sequentially
- Don't skip file parts
- When there are no more files to process, finish work using the appropriate tool

Start by getting the next file for processing."""

    # Create the agent with system prompt
    assistant = Assistant(
        llm=llm_cfg,
        name='Scanner Agent',
        description='Agent for processing files and structuring data',
        system_message=system_prompt,
        function_list=tools  # Pass the tools directly as function_list
    )
    
    # Wrap the assistant with conversation history management
    agent = ConversationAwareAgent(assistant)
    
    return agent


def process_next_file(agent: ConversationAwareAgent):
    """Process the next pending file with conversation history."""
    user_input = "Start processing the next unprocessed file. Get the file, analyze its content, and structure the information into categories and atomic data."
    
    # Get messages with conversation history
    messages = agent.get_conversation_messages(user_input)
    
    # Log the model request
    log_model_request(
        model_name=getattr(agent.assistant.llm, 'model', 'unknown'),
        prompt=user_input,
        parameters={"temperature": 0.3}
    )
    
    start_time = time.time()
    response = []
    for response in agent.assistant.run(messages=messages):
        pass
    
    # Update conversation history with the response
    agent.update_history_with_response(response)
    
    # Log the model response
    duration_ms = (time.time() - start_time) * 1000
    if response and isinstance(response, list) and len(response) > 0:
        last_message = response[-1]
        if 'content' in last_message:
            log_model_response(
                model_name=getattr(agent.assistant.llm, 'model', 'unknown'),
                response=last_message['content'],
                duration_ms=duration_ms
            )
    
    return response


def run_agent_loop():
    """Run the agent in a continuous loop."""
    agent = create_agent_executor()
    
    print("Agent started. Waiting for files to process...")
    
    while True:
        try:
            result = process_next_file(agent)
            print("\n" + "="*80)
            print("Processing result:")
            # Extract messages from result
            if isinstance(result, list) and len(result) > 0:
                last_message = result[-1]
                if 'content' in last_message:
                    print(last_message['content'])
                else:
                    print(result)
            else:
                print(result)
            print("="*80 + "\n")
            
            # Check if there are no more files to process
            # If the agent indicates there are no pending files, we can exit
            if isinstance(result, list) and len(result) > 0:
                last_message = result[-1]
                if 'content' in last_message and "no_pending_files" in str(last_message['content']).lower():
                    print("No more files to process. Finishing work...")
                    break
        except Exception as e:
            print(f"Error during processing: {e}")
            import traceback
            traceback.print_exc()
            break
    
    print("Agent finished work.")