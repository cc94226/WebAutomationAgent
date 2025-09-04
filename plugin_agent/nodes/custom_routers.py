import logging
from importlib import import_module
from typing import Any
from typing import Dict
from typing import Union

logger = logging.getLogger(__name__)


def import_custom_router(function_name: Union[str, None]):
    mod = "plugin_agent.nodes.custom_routers"
    if isinstance(function_name, str):
        func = getattr(import_module(mod), function_name)
        return func

    else:
        return None


def chat_router(
    state: Dict[str, Any],
) -> str:
    return "chat_agent"


###################################################################################################
# Please write you custom function you want to execute below this line
#
# IMPORTANT: The function should have the following signature:
#
# def example_decision_func(state: Dict[str, Any]) -> Literal['node1','node2']:
#     ...
#     return next_node_name
#
# The function should return only the next_node_name which must be serializable to string


def custom_decision_funcion(
    state: Dict[str, Any],
) -> str:
    next_node_name = str(state["next_node"])

    return next_node_name
