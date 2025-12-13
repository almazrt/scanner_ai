"""LangChain tools for the scanner agent."""
from langchain.tools import tool
from typing import Optional, List, Dict, Any
from api_client import ScannerAPIClient

# Initialize API client
api_client = ScannerAPIClient()


@tool
def get_next_pending_file_with_part() -> Dict[str, Any]:
    """
    Получить следующий необработанный файл с его первой необработанной частью.
    Возвращает информацию о файле и первую часть, требующую обработки.
    Используй эту функцию для получения следующего файла для обработки.
    """
    result = api_client.get_next_pending_file_with_part()
    if result is None:
        return {"status": "no_pending_files", "message": "Нет файлов, ожидающих обработки"}
    return result


@tool
def get_file_part(file_id: int, part_index: int) -> Dict[str, Any]:
    """
    Получить конкретную часть файла по её индексу.
    
    Args:
        file_id: ID файла
        part_index: Индекс части (начинается с 0)
    """
    return api_client.get_file_part(file_id, part_index)


@tool
def get_file_parts(
    file_id: int,
    status: Optional[str] = None,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Получить список частей файла.
    
    Args:
        file_id: ID файла
        status: Фильтр по статусу (pending, processing, processed, error). Если None, возвращает все.
        limit: Максимальное количество результатов
    """
    return api_client.get_file_parts(file_id, status=status, limit=limit)


@tool
def mark_file_part_as_processed(file_id: int, part_index: int) -> Dict[str, Any]:
    """
    Отметить часть файла как обработанную.
    
    Args:
        file_id: ID файла
        part_index: Индекс части
    """
    return api_client.mark_file_part_as_processed(file_id, part_index)


@tool
def mark_file_as_processed(file_id: int) -> Dict[str, Any]:
    """
    Отметить файл как полностью обработанный.
    Используй эту функцию только когда все части файла обработаны.
    
    Args:
        file_id: ID файла
    """
    return api_client.mark_file_as_processed(file_id)


@tool
def get_categories(limit: int = 100) -> List[Dict[str, Any]]:
    """
    Получить список всех категорий.
    Используй эту функцию для поиска существующих категорий перед созданием новых.
    
    Args:
        limit: Максимальное количество результатов
    """
    return api_client.get_categories(limit=limit)


@tool
def get_category(category_id: int) -> Dict[str, Any]:
    """
    Получить информацию о категории по её ID.
    
    Args:
        category_id: ID категории
    """
    return api_client.get_category(category_id)


@tool
def get_category_tree(category_id: int) -> Dict[str, Any]:
    """
    Получить дерево категорий, начиная с указанной категории.
    Полезно для понимания иерархии категорий.
    
    Args:
        category_id: ID категории, от которой начинать дерево
    """
    return api_client.get_category_tree(category_id)


@tool
def create_category(title: str, parent_id: int = 0) -> Dict[str, Any]:
    """
    Создать новую категорию.
    
    Args:
        title: Название категории (должно быть понятным и отражать содержание)
        parent_id: ID родительской категории (0 для корневых категорий)
    """
    return api_client.create_category(title, parent_id)


@tool
def create_data(title: str, category_id: int, data: str) -> Dict[str, Any]:
    """
    Создать новую запись данных.
    Каждая запись должна представлять одну смысловую единицу (атомарность).
    
    Args:
        title: Заголовок записи (краткое описание смысловой единицы)
        category_id: ID категории, к которой относится запись
        data: Содержимое записи (текст смысловой единицы)
    """
    return api_client.create_data(title, category_id, data)


@tool
def all_files_processed_exit() -> Dict[str, Any]:
    """
    Сигнал о том, что все файлы обработаны, завершить скрипт.
    Используй эту функцию когда все файлы были обработаны и можно завершить выполнение скрипта.
    """
    import sys
    print("Все файлы обработаны. Завершение работы...")
    sys.exit(0)


def get_all_tools():
    """Get all available tools for the agent."""
    return [
        get_next_pending_file_with_part,
        get_file_part,
        get_file_parts,
        mark_file_part_as_processed,
        mark_file_as_processed,
        get_categories,
        get_category,
        get_category_tree,
        create_category,
        create_data,
        all_files_processed_exit,
    ]
