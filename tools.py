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
    description = "Get the next unprocessed file with its first unprocessed part. Returns information about the file and the first part requiring processing. Use this function to get the next file for processing."
    parameters = []

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: get_next_pending_file_with_part with params: {params}")
        result = api_client.get_next_pending_file_with_part()
        if result is None:
            tool_logger.info("Tool result: No pending files found")
            return json.dumps({"status": "no_pending_files", "message": "No files pending processing"}, ensure_ascii=False)
        tool_logger.info(f"Tool result: {result}")
        return json.dumps(result, ensure_ascii=False)


@register_tool('get_file_part')
class GetFilePart(BaseTool):
    description = "Get a specific part of a file by its index."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'File ID',
            'required': True,
        },
        {
            'name': 'part_index',
            'type': 'integer',
            'description': 'Part index (starts from 0)',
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
    description = "Get a list of file parts."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'File ID',
            'required': True,
        },
        {
            'name': 'status',
            'type': 'string',
            'description': 'Status filter (pending, processing, processed, error). If None, returns all.',
            'required': False,
        },
        {
            'name': 'limit',
            'type': 'integer',
            'description': 'Maximum number of results',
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
    description = "Mark a file part as processed."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'File ID',
            'required': True,
        },
        {
            'name': 'part_index',
            'type': 'integer',
            'description': 'Part index',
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
    description = "Mark a file as completely processed. Use this function only when all parts of the file have been processed."
    parameters = [
        {
            'name': 'file_id',
            'type': 'integer',
            'description': 'File ID',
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
    description = "Get a list of all categories. Use this function to search for existing categories before creating new ones."
    parameters = [
        {
            'name': 'limit',
            'type': 'integer',
            'description': 'Maximum number of results',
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
    description = "Get information about a category by its ID."
    parameters = [
        {
            'name': 'category_id',
            'type': 'integer',
            'description': 'Category ID',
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
    description = "Get a category tree, starting from the specified category. Useful for understanding category hierarchy."
    parameters = [
        {
            'name': 'category_id',
            'type': 'integer',
            'description': 'Category ID to start the tree from',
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
    description = "Create a new category."
    parameters = [
        {
            'name': 'title',
            'type': 'string',
            'description': 'Category title (should be clear and reflect the content)',
            'required': True,
        },
        {
            'name': 'parent_id',
            'type': 'integer',
            'description': 'Parent category ID (0 for root categories)',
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
    description = "Create a new data record. Each record should represent one meaningful unit (atomicity)."
    parameters = [
        {
            'name': 'title',
            'type': 'string',
            'description': 'Record title (brief description of the meaningful unit)',
            'required': True,
        },
        {
            'name': 'category_id',
            'type': 'integer',
            'description': 'Category ID to which the record belongs',
            'required': True,
        },
        {
            'name': 'data',
            'type': 'string',
            'description': 'Record content (text of the meaningful unit)',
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
    description = "Signal that all files have been processed, finish the script. Use this function when all files have been processed and the script execution can be finished."
    parameters = []

    def call(self, params: str, **kwargs) -> str:
        tool_logger.info(f"Tool call: all_files_processed_exit with params: {params}")
        import sys
        print("All files processed. Finishing work...")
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