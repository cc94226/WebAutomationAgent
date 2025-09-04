import concurrent.futures
import logging
import os, json
import traceback
from typing import Any
from typing import Dict
from typing import Union

from celery import Celery
from dotenv import load_dotenv
from langgraph.graph.graph import CompiledGraph

from plugin_agent.agent_executor import AgentExecutor
from plugin_agent.graph_builder import GraphBuilder
from plugin_agent.nodes.human_feedback_evaluation import HumanFeedbackEvaluation
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_err_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.utils.dbutils import DatabaseExecutor
from plugin_agent.utils.utils import create_date_time

logger = logging.getLogger(__name__)

db_client = DatabaseExecutor()

load_dotenv(".env")

celery = Celery(__name__)
celery.conf.namespace = "CELERY"
# celery.conf.broker_url = os.environ["CELERY_BROKER_URL"]
# celery.conf.result_backend = os.environ["CELERY_RESULT_BACKEND"]
celery.conf.broker_connection_retry_on_startup = True


def kickstart_graph(
    graph: CompiledGraph, initial_state: Dict, state_config: Dict, debug: bool
) -> Union[Dict[str, Any], Any]:
    return graph.invoke(input=initial_state, config=state_config, debug=debug)


@celery.task(name="collect_human_feedback")
def collect_human_feedback(
    human_input: str,
    last_state: CompiledGraph,
    request_body: Dict,
):
    custom_human_feedback = HumanFeedbackEvaluation(
        human_feedback=human_input,
        ai_output=last_state["messages"][-1]["ai"],
        request_body=request_body,
        db_client=DatabaseExecutor(),
    )
    custom_human_feedback.save_human_feedback_evaluation(last_state["messages"])

def load_config():
    directory = "configurations"
    filename = "guidewire-test-agent-config.json"

    print("in file")
    with open(os.path.join(directory, filename), 'r') as file:  
        # Load the JSON data from the file and parse it into a dictionary  
        data = json.load(file)  

        version = data["version"]
        if not isinstance(version, int):
            message = "version should be an int"

                # raise ValueError(message)

        description = data["description"]
        if not isinstance(description, str):
            message = "description should be a string"
                # raise ValueError(message)

        use_case = data["useCase"]
        if not isinstance(use_case, str):
            message = "useCase should be a string"
                # raise ValueError(message)

        if not isinstance(data["agentWorkflow"], dict):
            message = "agentWorkflow should be a dictionary"
                # raise ValueError(message)

            # graph_builder = GraphBuilder(config=data["agentWorkflow"], request_body={}, debug=True)
            # graph = graph_builder.build_and_compile(checkpointer="memory")
            # ascii_graph = graph.get_graph().draw_ascii()
            # graph_builder.validate_config_keys()
        return version, data["agentWorkflow"]

        # except Exception as error:
        #     logger.error(construct_message({"step": "Validating File", "status": "error", "error": str(error)}))
        #     err_msg = "".join(traceback.TracebackException.from_exception(error).format())
        #     return err_msg, 400

        # Uploading the configuration to postgres db
        

def execute_workflow_2(request_body: Dict):
    endpoint_name = "trigger"

    DEBUG = False
    print(0)
    import time

        # with open("./logging/_original_logging.txt", "a") as f:
        #     f.write("in execute_workflow_2\n")
    session_id = request_body.get("sessionId")
    write_logging_file("in execute_workflow_2\n", session_id)

        # Getting all variables from request body
    correlation_id = request_body.get("correlationId")
    session_id = request_body.get("sessionId")
    usecase_name = request_body.get("useCase", "")
    user_prompt = request_body.get("userPrompt", "")
    version = request_body.get("version", "")
    chat_id = request_body.get("chatId", "")

        # version, graph_config = obtain_graph_config(db_client=db_client, version=version, usecase_name=usecase_name)
    print(1) 
    version, graph_config = load_config()
    print(1.5)    
    graph_builder = GraphBuilder(config=graph_config, request_body=request_body, debug=DEBUG)
    print(1.75)
    graph = graph_builder.build_and_compile()
    print(2)   
    config = {"configurable": {"thread_id": session_id}, "recursion_limit": 1500}

    initial_state = graph_builder.get_initial_state(
                timestamp=create_date_time(), correlation_id=correlation_id, session_id=session_id
            )
    print(3) 
    print(initial_state)
    print("-------")
    print(graph)
    print("-------")
    print(config)
    print("-------")
    ascii_graph = graph.get_graph().draw_ascii()
    print(ascii_graph)
    try:
        last_event = kickstart_graph(graph, initial_state=initial_state, state_config=config, debug=False)
        print(4) 
    except TypeError:
        logger.warning("catch json at end!")
        result = "Agent Execution Done"
        res = {
            "result": result,
            "sessionId": session_id,
            "useCase": usecase_name,
            "correlationId": correlation_id,
        }, 200
    
    except Exception as e:
        error_message = f"An error has occurred in execute_workflow_2: {e}"
        logger.warning(error_message)
        print(''.join(traceback.TracebackException.from_exception(e).format()), session_id)

    result = last_event["messages"][-1]["ai"]
    res = {
            "result": result,
            "sessionId": session_id,
            "useCase": usecase_name,
            "correlationId": correlation_id,
        }, 200

    write_logging_file("in execute_workflow_2 done\n", session_id)

    # res = "GraphBuilder done"

    # try:
        

    # except TypeError:
    #     logger.warning("catch json at end!")
    #     result = "Agent Execution Done"
    #     res = {
    #         "result": result,
    #         "sessionId": session_id,
    #         "useCase": usecase_name,
    #         "correlationId": correlation_id,
    #     }, 200

    #     write_logging_file("=======================================\n", session_id)
    #     write_logging_file("Agent Execution Completed\n", session_id)
    #     write_logging_file("Session ID: " + str(session_id) + "\n", session_id)
    #     write_logging_file("=======================================\n",  session_id)

    # except Exception as e:
    #     error_message = f"An error has occurred in execute_workflow_2: {e}"
    #     logger.warning(error_message)
    #     write_err_logging_file(''.join(traceback.TracebackException.from_exception(e).format()), session_id)

    #     res = {
    #         "sessionID": session_id,
    #         "useCase": usecase_name,
    #         "error": error_message,
    #         "threadId": session_id,
    #     }, 400

    return res


@celery.task(name="run_agent_remotely", trail=True)
def run_agent_remotely(
    framework: str,
    config: Dict[str, Any],
    task: str,
    state: Dict[str, Any],
    read_from_key: str,
    memory_buffer_size: int,
    request_body: Dict[str, Any],
):
    agent_executor = AgentExecutor(framework=framework, config=config)

    response, state, task = agent_executor.run(
        task=task,
        state=state,
        read_from_key=read_from_key,
        memory_buffer_size=memory_buffer_size,
        request_body=request_body,
    )

    return response, state, task
