import datetime
import json
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple
from typing import Union

from dotenv import load_dotenv

load_dotenv()

# from crewai.telemetry import Telemetry

from plugin_agent.utils.dbutils import DatabaseExecutor


def off_telemetry():
    def noop(*args, **kwargs):
        pass

    # for attr in dir(Telemetry):
    #     if callable(getattr(Telemetry, attr)) and not attr.startswith("__"):
    #         setattr(Telemetry, attr, noop)


def clean_messages(messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    filtered_messages = []
    for msg in messages:
        human_content = msg.get("human", "").strip()
        ai_content = msg.get("ai", "").strip()

        if human_content not in ["", " "] or ai_content not in ["", " "]:
            filtered_messages.append(msg)

    return filtered_messages


def append_to_messages(message: Dict[str, Any], messages: Union[List[Dict[str, Any]], None]) -> List[Dict[str, Any]]:
    try:
        messages = messages + [message]

    except Exception:
        messages = [message]

    return clean_messages(messages)


def format_messages(messages: Union[None, List[Dict[str, Any]]], size_of_buffer: int = 10) -> str:
    s = ""
    if messages:
        for msg in messages[-size_of_buffer:]:  # Limiting the number of messages to 10
            for key, value in msg.items():
                s += f"{key}: {value}\n"
        s = s.strip()

    return s


def get_last_messages(messages: List[Dict[str, Any]], number_messages: int) -> List[Dict[str, Any]]:
    "Get last number_messages from the history."
    if len(messages) <= number_messages:
        return messages
    else:
        return messages[-number_messages:]


def create_date_time():
    """This function creates date and time"""
    now = datetime.datetime.now()
    date_time = now.strftime("%Y-%m-%d %H:%M:%S")
    return date_time


def update_time_state(state: Dict[str, Any]):
    """This function updates the state."""
    state["timestamp"] = create_date_time()
    return state


def get_initial_state(state: Dict, state_values: Dict, timestamp: str, correlation_id: str, session_id: str):
    """This function creates the initial state"""
    state_values["timestamp"] = timestamp
    state_values["correlation_id"] = correlation_id
    state_values["session_id"] = session_id
    state_values["messages"] = []
    state_values["step"] = 0
    state_values["current_node"] = None

    filtered_values = {}
    for key in state.__annotations__.keys():
        if key in state_values:
            filtered_values[key] = state_values[key]

    return state(**filtered_values)


def obtain_graph_config(
    db_client: DatabaseExecutor,
    version: Union[str, int],
    usecase_name: str,
) -> Tuple[int, Dict[str, Any]]:
    if version == "latest":
        records = db_client.select(
            "graph_configs", ["version", "agent_workflow"], f"use_case = '{usecase_name}'"
        )

    else:
        records = db_client.select(
            "graph_configs",
            ["version", "agent_workflow"],
            f"use_case = '{usecase_name}' AND version = '{version}'",
        )
    # status - completed, error

    if len(records) == 0:
        raise ValueError("No configuration found for the given usecase and version")

    record = records[-1]
    version, graph_config = record["version"], record["agent_workflow"]
    return version, graph_config


def update_job_status(
    db_client: DatabaseExecutor,
    request_body: Dict,
) -> None:
    session_id = request_body.get("sessionId")
    if db_client.is_table_exists("checkpoints"):
        check_session_id_history = db_client.select("checkpoints", "thread_id", f"thread_id ='{session_id}'")
    else:
        check_session_id_history = []
    if len(check_session_id_history) == 0:
        current_time = create_date_time()
        db_client.insert(
            "trigger_record",
            {
                "sessionid": request_body.get("sessionId"),
                "request_payload": json.dumps(request_body),
                "use_case": request_body.get("useCase"),
                "status": "In progress",
                "created_time": current_time,
                "updated_time": current_time,
            },
        )
