"""Qwen-Agent tools for the scanner agent."""
import json
import logging
from typing import Optional, List, Dict, Any
from api_client import ScannerAPIClient
from qwen_agent.tools.base import BaseTool, register_tool

# Initialize API client
api_client = ScannerAPIClient()

# Set up logger for tools
tool_logger = logging.getLogger("scanner_ai.tools")


@register_tool('get_next_pending_file_with_part')
class GetNextPendingFileWithPart(BaseTool):
    description = "Получить следующий необработанный файл с его первой необработанной частью. Возвращает информацию о файле и первую часть, требующую обработки. Используй эту функцию для получения следующего файла для обработки."
    parameters = []

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: get_next_pending_file_with_part with params: {params}")
        result = api_client.get_next_pending_file_with_part()
        if result is None:
            tool_logger.info("Tool result: No pending files found")
            return json.dumps({"status": "no_pending_files", "message": "Нет файлов, ожидающих обработки"}, ensure_ascii=False)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('get_file_part')
class GetFilePart(BaseTool):
    description = "Получить конкретную часть файла по её индексу."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'ID файла',
            'required': True,
        },
        {
            'name': 'part_index',
            'type': 'integer',
            'description': 'Индекс части (начинается с 0)',
            'required': True,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: get_file_part with params: {params}")
        params_dict = json.loads(params)
        file_id = params_dict['file_id']
        part_index = params_dict['part_index']
        result = api_client.get_file_part(file_id, part_index)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('get_file_parts')
class GetFileParts(BaseTool):
    description = "Получить список частей файла."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'ID файла',
            'required': True,
        },
        {
            'name': 'status',
            'type': 'string',
            'description': 'Фильтр по статусу (pending, processing, processed, error). Если None, возвращает все.',
            'required': False,
        },
        {
            'name': 'limit',
            'type': 'integer',
            'description': 'Максимальное количество результатов',
            'required': False,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: get_file_parts with params: {params}")
        params_dict = json.loads(params)
        file_id = params_dict['file_id']
        status = params_dict.get('status', None)
        limit = params_dict.get('limit', 100)
        result = api_client.get_file_parts(file_id, status=status, limit=limit)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('mark_file_part_as_processed')
class MarkFilePartAsProcessed(BaseTool):
    description = "Отметить часть файла как обработанную."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'ID файла',
            'required': True,
        },
        {
            'name': 'part_index',
            'type': 'integer',
 'description': 'Индекс части',
            'required': True,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: mark_file_part_as_processed with params: {params}")
        params_dict = json.loads(params)
        file_id = params_dict['file_id']
        part_index = params_dict['part_index']
        result = api_client.mark_file_part_as_processed(file_id, part_index)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('mark_file_as_processed')
class MarkFileAsProcessed(BaseTool):
    description = "Отметить файл как полностью обработанный. Используй эту функцию только когда все части файла обработаны."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'ID файла',
            'required': True,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: mark_file_as_processed with params: {params}")
        params_dict = json.loads(params)
        file_id = params_dict['file_id']
        result = api_client.mark_file_as_processed(file_id)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('get_categories')
class GetCategories(BaseTool):
    description = "Получить список всех категорий. Используй эту функцию для поиска существующих категорий перед созданием новых."
    parameters = [
        {
            'name': 'limit',
            'type': 'integer',
            'description': 'Максимальное количество результатов',
            'required': False,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: get_categories with params: {params}")
        params_dict = json.loads(params)
        limit = params_dict.get('limit', 100)
        result = api_client.get_categories(limit=limit)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('get_category')
class GetCategory(BaseTool):
    description = "Получить информацию о категории по её ID."
    parameters = [
        {
            'name': 'category_id',
            'type': 'integer',
            'description': 'ID категории',
            'required': True,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: get_category with params: {params}")
        params_dict = json.loads(params)
        category_id = params_dict['category_id']
        result = api_client.get_category(category_id)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('get_category_tree')
class GetCategoryTree(BaseTool):
    description = "Получить дерево категорий, начиная с указанной категории. Полезно для понимания иерархии категорий."
    parameters = [
        {
            'name': 'category_id',
            'type': 'integer',
            'description': 'ID категории, от которой начинать дерево',
            'required': True,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: get_category_tree with params: {params}")
        params_dict = json.loads(params)
        category_id = params_dict['category_id']
        result = api_client.get_category_tree(category_id)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('create_category')
class CreateCategory(BaseTool):
    description = "Создать новую категорию."
    parameters = [
        {
            'name': 'title',
            'type': 'string',
            'description': 'Название категории (должно быть понятным и отражать содержание)',
            'required': True,
        },
        {
            'name': 'parent_id',
            'type': 'integer',
            'description': 'ID родительской категории (0 для корневых категорий)',
            'required': False,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: create_category with params: {params}")
        params_dict = json.loads(params)
        title = params_dict['title']
        parent_id = params_dict.get('parent_id', 0)
        result = api_client.create_category(title, parent_id)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('create_data')
class CreateData(BaseTool):
    description = "Создать новую запись данных. Каждая запись должна представлять одну смысловую единицу (атомарность)."
    parameters = [
        {
            'name': 'title',
            'type': 'string',
            'description': 'Заголовок записи (краткое описание смысловой единицы)',
            'required': True,
        },
        {
            'name': 'category_id',
            'type': 'integer',
            'description': 'ID категории, к которой относится запись',
            'required': True,
        },
        {
            'name': 'data',
            'type': 'string',
            'description': 'Содержимое записи (текст смысловой единицы)',
            'required': True,
        }
    ]

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: create_data with params: {params}")
        params_dict = json.loads(params)
        title = params_dict['title']
        category_id = params_dict['category_id']
        data = params_dict['data']
        result = api_client.create_data(title, category_id, data)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('all_files_processed_exit')
class AllFilesProcessedExit(BaseTool):
    description = "Сигнал о том, что все файлы обработаны, завершить скрипт. Используй эту функцию когда все файлы были обработаны и можно завершить выполнение скрипта."
    parameters = []

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: all_files_processed_exit with params: {params}")
        import sys
        print("Все файлы обработаны. Завершение работы...")
        sys.exit(0)


def get_all_tools():
    """Get all available tools for the agent."""
    return [
        GetNextPendingFileWithPart(),
        GetFilePart(),
        GetFileParts(),
        MarkFilePartAsProcessed(),
        MarkFileAsProcessed(),
        GetCategories(),
        GetCategory(),
        GetCategoryTree(),
        CreateCategory(),
        CreateData(),
        AllFilesProcessedExit(),
    ]