import logging
from importlib import import_module
from typing import List
from typing import Union

# from langchain.pydantic_v1 import BaseModel
# from langchain.pydantic_v1 import Field
# from langchain.tools import tool

# logger = logging.getLogger(__name__)


# def import_tool(tool_name: Union[str, List[str], None]):
#     mod = "plugin_agent.agents.tools"

#     if isinstance(tool_name, list):
#         tools = []
#         for t in tool_name:
#             tool = getattr(import_module(mod), t)
#             tools.append(tool)
#         return tools

#     elif isinstance(tool_name, str):
#         tool = getattr(import_module(mod), tool_name)
#         return [tool]

#     else:
#         return []


# ###################################################################################################
# # Please write you custom tools below this line


# class SearchInput(BaseModel):
#     query: str = Field(description="should be a search query")


# @tool("web-search-tool", args_schema=SearchInput, return_direct=True)
# def web_search_tool(query: str) -> str:
#     """Tool to search the web for a given query."""
#     return f"Search results for: {query}"
