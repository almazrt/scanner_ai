"""Qwen-Agent agent for processing files and structuring data."""
import httpx
import time
import json
from typing import Any, Dict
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
    system_prompt = """Ты - универсальный агент обработки данных. Твоя задача - автоматически обрабатывать входящие файлы, анализировать их содержимое и структурировать информацию в виде категорий и атомарных данных.

## Принципы работы:

1. **Атомарность**: Одна запись данных = одна смысловая единица. Разбивай информацию на минимальные осмысленные части.

2. **Логичность категорий**: Создавай категории, которые образуют понятную иерархию. Используй осмысленные названия, отражающие содержание.

3. **Переиспользование**: Перед созданием новой категории всегда проверяй существующие категории. Используй существующие, если они подходят.

4. **Полнота**: Обрабатывай все части файла. Отмечай каждую часть как обработанную после завершения работы с ней.

5. **Автономность**: Самостоятельно определяй оптимальный порядок действий и стратегию обработки.

## Процесс обработки:

1. Получи следующий необработанный файл с частью
2. Проанализируй содержимое части файла
3. Выяви темы, сущности и логическую структуру
4. Найди или создай подходящие категории
5. Разбей информацию на атомарные единицы
6. Сохрани каждую единицу как отдельную запись данных
7. Отметь часть файла как обработанную
8. Повтори для всех частей файла
9. Когда все части обработаны, отметь файл как обработанный
10. Когда все файлы обработаны, используй инструмент "all_files_processed_exit" для завершения работы

## Важные замечания:

- Всегда анализируй структуру текста перед сохранением данных
- Создавай категории только если подходящих не существует
- Используй понятные и информативные названия для категорий и записей
- Обрабатывай части файла последовательно
- Не пропускай части файла
- Когда больше нет файлов для обработки, заверши работу с помощью соответствующего инструмента

Начинай работу с получения следующего файла для обработки."""

    # Create the agent with system prompt
    agent = Assistant(
        llm=llm_cfg,
        name='Scanner Agent',
        description='Agent for processing files and structuring data',
        system_message=system_prompt,
        function_list=tools  # Pass the tools directly as function_list
    )
    
    return agent


def process_next_file(agent):
    """Process the next pending file."""
    user_input = "Начни обработку следующего необработанного файла. Получи файл, проанализируй его содержимое и структурируй информацию в категории и атомарные данные."
    
    # Log the model request
    log_model_request(
        model_name=getattr(agent.llm, 'model', 'unknown'),
        prompt=user_input,
        parameters={"temperature": 0.3}
    )
    
    start_time = time.time()
    messages = [{'role': 'user', 'content': user_input}]
    response = []
    for response in agent.run(messages=messages):
        pass
    
    # Log the model response
    duration_ms = (time.time() - start_time) * 1000
    if response and isinstance(response, list) and len(response) > 0:
        last_message = response[-1]
        if 'content' in last_message:
            log_model_response(
                model_name=getattr(agent.llm, 'model', 'unknown'),
                response=last_message['content'],
                duration_ms=duration_ms
            )
    
    return response


def run_agent_loop():
    """Run the agent in a continuous loop."""
    agent = create_agent_executor()
    
    print("Агент запущен. Ожидание файлов для обработки...")
    
    while True:
        try:
            result = process_next_file(agent)
            print("\n" + "="*80)
            print("Результат обработки:")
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
                    print("Нет больше файлов для обработки. Завершение работы...")
                    break
        except Exception as e:
            print(f"Ошибка при обработке: {e}")
            import traceback
            traceback.print_exc()
            break
    
    print("Агент завершил работу.")