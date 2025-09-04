import logging
import os
from typing import Any
from typing import Dict

from celery_worker import run_agent_remotely
from plugin_agent.agent_executor import AgentExecutor
from plugin_agent.utils.llm_utils import get_llm
from plugin_agent.utils.utils import append_to_messages
from plugin_agent.utils.utils import update_time_state
from utils.logger import construct_message

logger = logging.getLogger(__name__)


def base_node(
    state: Dict,
    node_name: str,
    agent_framework: str,
    agent_conf: Dict,
    debug: bool,
    request_body: Dict,
    read_from: Dict,
    write_to: Dict,
) -> Dict:
    "Base node used in the graphs."
    state = update_time_state(state)
    state["current_node"] = node_name

    logger.info(construct_message({"Step": f"{node_name}", "Status": "Start"}))

    execution_type = agent_conf.get("execution_type")

    if isinstance(execution_type, dict):
        execution_type, queue_name = execution_type["type"], execution_type["queue_name"]

    elif isinstance(execution_type, str):
        queue_name = None

    if agent_conf["execution_type"] == "local" or os.getenv("FLASK_ENV") == "development":
        logger.info(construct_message({"Step": f"Running {node_name} locally", "Status": "Start"}))
        agent_executor = AgentExecutor(framework=agent_framework, config=agent_conf)
        response, state, task = agent_executor.run(
            task=agent_conf.get("task", ""),
            state=state,
            read_from_key="messages" if not read_from else read_from["key"],
            memory_buffer_size=agent_conf.get("memory_buffer", 10),
            request_body=request_body,
        )

    elif agent_conf["execution_type"] == "remote":
        logger.info(construct_message({"Step": f"Running {node_name} remotely", "Status": "Start"}))
        worker_response = run_agent_remotely.apply_async(
            kwargs={
                "framework": agent_framework,
                "config": agent_conf,
                "task": agent_conf.get("task", ""),
                "state": state,
                "read_from_key": "messages" if not read_from else read_from["key"],
                "memory_buffer_size": agent_conf.get("memory_buffer", 10),
                "request_body": request_body,
            },
            queue=queue_name,
        )

        response, state, task = worker_response.wait(disable_sync_subtasks=False)

    logger.info(construct_message({"Step": f"{node_name}", "Status": "End"}))

    # state["messages"] = append_to_messages({"human": str(task)}, state["messages"])
    # state["messages"] = append_to_messages({"ai": str(response)}, state["messages"])

    # state["step"] += 1

    if debug:
        logger.info("=" * 50)
        logger.info("STEP: %s, NODE NAME: %s", state["step"], node_name)
        logger.info("MESSAGES: %s", state["messages"])

        if read_from:
            logger.info("READ FROM: %s", read_from["key"])
            logger.info("READ VALUE: %s", state[read_from["key"]])

        if write_to:
            logger.info("WRITE TO: %s", write_to["key"])
            logger.info("WRITE VALUE: %s", response)

        logger.info("=" * 50)

    if write_to:
        if write_to["if_exists"] == "replace":
            state[write_to["key"]] = response
        elif write_to["if_exists"] == "append":
            state[write_to["key"]] += response

    return state


def base_router_node(
    state: Dict, routing_conditions: Dict, debug: bool, custom_decision_func: Any
) -> str:
    if custom_decision_func:
        response = custom_decision_func(state)

    else:
        last_message = state["messages"][-1]
        last_message_text = last_message["ai"] if last_message.get("ai") else last_message["human"]
        state = update_time_state(state)
        llm = get_llm(deployment_name="gpt-4o", temperature=0.2)
        prompt = f"""You are AI assistant responsible for classifying the text.
        Take a look at the text below, and choose the appropriate route that satify the condition.

        ###
        Text: {last_message_text}
        ###


        IMPORTANT:
        - Return only the route name (e.g. 'agent1') without any additional text.

        Below are the routing options:
        """

        for route, condition in routing_conditions.items():
            prompt += f"\nReturn '{route}' if Text is referring to - {condition}"

        response = llm.invoke(prompt).content.lower().strip()

    if debug:
        logger.info("=" * 50)
        logger.info("STEP: %s", state["step"])
        if custom_decision_func:
            logger.info("Using custom decision function")
        logger.info("ROUTING TO: %s", response)
        logger.info("=" * 50)

    logger.info(construct_message({"Step": "Routing", "Info": f"Routing to {response}"}))
    return response
