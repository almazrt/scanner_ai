"""LangChain agent for processing files and structuring data."""
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL
from tools import get_all_tools


def create_agent_executor():
    """Create and configure the scanner agent."""
    
    # Initialize the LLM with OpenRouter
    model = ChatOpenAI(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        temperature=0.3,  # Lower temperature for more consistent results
    )
    
    # Get all tools
    tools = get_all_tools()
    
    # Create the agent with system prompt
    agent = create_agent(
        model=model,
        tools=tools,
        state_modifier="""Ты - универсальный агент обработки данных. Твоя задача - автоматически обрабатывать входящие файлы, анализировать их содержимое и структурировать информацию в виде категорий и атомарных данных.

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

## Важные замечания:

- Всегда анализируй структуру текста перед сохранением данных
- Создавай категории только если подходящих не существует
- Используй понятные и информативные названия для категорий и записей
- Обрабатывай части файла последовательно
- Не пропускай части файла

Начинай работу с получения следующего файла для обработки."""
    )
    
    return agent


def process_next_file(agent):
    """Process the next pending file."""
    result = agent.invoke({
        "messages": [{
            "role": "user",
            "content": "Начни обработку следующего необработанного файла. Получи файл, проанализируй его содержимое и структурируй информацию в категории и атомарные данные."
        }]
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
            if "messages" in result:
                last_message = result["messages"][-1]
                if hasattr(last_message, "content"):
                    print(last_message.content)
                else:
                    print(str(last_message))
            else:
                print(result)
            print("="*80 + "\n")
        except Exception as e:
            print(f"Ошибка при обработке: {e}")
            import traceback
            traceback.print_exc()
            break
