import json
import logging
from langchain_core.callbacks import BaseCallbackHandler

logger = logging.getLogger(__name__)

class RequestLoggingHandler(BaseCallbackHandler):
    def on_llm_start(self, serialized, prompts, **kwargs):
        logger.info(f"LLM Request: {prompts}\n")

    def on_llm_end(self, response, **kwargs):
        logger.info(f"LLM Response: {response}\n")

    def on_tool_start(self, serialized, input_str, **kwargs):
        logger.info(f"Tool Request: {input_str}\n")

    def on_tool_end(self, output, **kwargs):
        logger.info(f"Tool Response: {output}\n")

    def on_chain_start(self, serialized, inputs, **kwargs):
        logger.info(f"Chain Start: {inputs}\n")

    def on_chain_end(self, outputs, **kwargs):
        logger.info(f"Chain End: {outputs}\n")

    def on_agent_action(self, action, **kwargs):
        logger.info(f"Agent Action: {action}\n")

    def on_agent_finish(self, finish, **kwargs):
        logger.info(f"Agent Finish: {finish}\n")