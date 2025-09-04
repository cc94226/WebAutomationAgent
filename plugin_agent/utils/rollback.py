import logging
import re
from typing import Any
from typing import Dict
from typing import Tuple
from typing import Union

from langgraph.graph.graph import CompiledGraph

logger = logging.getLogger(__name__)


def parse_thread_ts(user_prompt: str) -> Tuple[str, bool]:
    """
    Parses the user prompt to extract the thread_ts value.
    The thread content's has to equal exactly to: 'Go back to a past state with thread_ts: <thread_ts>'

    Args:
        user_prompt (str): The user prompt containing the thread_ts value.

    Returns:
        Tuple[str, bool]: A tuple containing the extracted thread_ts value and a boolean indicating whether the extraction was successful.

    Example:
        >>> parse_thread_ts("Go back to a past state with thread_ts: 12345678-abcd-1234-abcd-1234567890ab")
        ('12345678-abcd-1234-abcd-1234567890ab', True)
    """
    pattern = r"Go back to a past state with thread_ts: ([\w-]+)"
    match = re.search(pattern, user_prompt)
    if match:
        thread_ts = match.group(1)
        return thread_ts, True
    else:
        return "", False


def rollback_graph(
    graph: CompiledGraph,
    state_config: Dict,
    debug: bool,
    request_body: Dict,
    thread_ts: str,
) -> Union[Dict[str, Any], Any]:
    """
    Rolls back the given graph to a specific thread timestamp (ts) and node

    Args:
        graph (CompiledGraph): The compiled graph object.
        state_config (Dict): The configuration for the graph state.
        debug (bool): Flag indicating whether to enable debug mode.
        request_body (Dict): The request body containing additional information.
        thread_ts (str): The thread timestamp to roll back to.

    Returns:
        Union[Dict[str, Any], Any]: The result of invoking the graph after rollback.
    """
    all_past_thread_ts = []
    for state in graph.get_state_history(state_config):
        all_past_thread_ts.append(state.config["configurable"]["thread_ts"])
    if thread_ts not in all_past_thread_ts:
        raise ValueError(
            f"Rollback unsuccessful. There is no graph state with thread_ts: {thread_ts}"
        )

    state_config["configurable"]["thread_ts"] = thread_ts
    past_state = graph.get_state(config=state_config).values
    past_node = graph.get_state(config=state_config).values["current_node"]

    logger.info(f"Rolling back the Graph to the ts: {thread_ts}")
    logger.info(f"Rolling back the Graph to the node: {past_node}")

    graph.update_state(config=state_config, values=past_state, as_node=past_node)
    return graph.invoke(input=None, config=state_config, debug=debug)
