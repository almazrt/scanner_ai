"""LangChain agent for processing files and structuring data."""
import httpx
import time
import json
from typing import Any, Dict
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL
from tools import get_all_tools
from logger import openrouter_logger, log_openrouter_request, log_openrouter_response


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
    
    # Create sync client with event hooks (LangChain uses sync client)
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
    
    # Initialize the LLM with OpenRouter
    model = ChatOpenAI(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        temperature=0.3,  # Lower temperature for more consistent results
        http_client=http_client,  # Use custom logging client
    )
    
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
    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt=system_prompt
    )
    
    return agent


def process_next_file(agent):
    """Process the next pending file."""
    result = agent.invoke({
        "input": "Начни обработку следующего необработанного файла. Получи файл, проанализируй его содержимое и структурируй информацию в категории и атомарные данные."
    })
    return result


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
            if "output" in result:
                print(result["output"])
            else:
                print(result)
            print("="*80 + "\n")
            
            # Check if there are no more files to process
            # If the agent indicates there are no pending files, we can exit
            if "output" in result and "no_pending_files" in str(result["output"]).lower():
                print("Нет больше файлов для обработки. Завершение работы...")
                break
        except Exception as e:
            print(f"Ошибка при обработке: {e}")
            import traceback
            traceback.print_exc()
            break
    
    print("Агент завершил работу.")
