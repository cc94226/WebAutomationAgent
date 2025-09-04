import logging
import time
import traceback
from importlib import import_module
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple
from typing import Union

from plugin_agent.nodes.WTA.action.play_wright_actions.aggregate_type import (
    aggregate_type,
)
from plugin_agent.nodes.WTA.action.play_wright_actions.click import click
from plugin_agent.nodes.WTA.action.play_wright_actions.click_n_dialog import (
    click_n_dialog,
)
from plugin_agent.nodes.WTA.action.play_wright_actions.double_click import double_click
from plugin_agent.nodes.WTA.action.play_wright_actions.fileupload import fileupload
from plugin_agent.nodes.WTA.action.play_wright_actions.hover import hover
from plugin_agent.nodes.WTA.action.play_wright_actions.multiple_click import (
    multiple_click,
)
from plugin_agent.nodes.WTA.action.play_wright_actions.press import press
from plugin_agent.nodes.WTA.action.play_wright_actions.search import search
from plugin_agent.nodes.WTA.action.play_wright_actions.select import select
from plugin_agent.nodes.WTA.action.play_wright_actions.type_text import type_text
from plugin_agent.nodes.WTA.action.play_wright_actions.fill_text import fill_text
from plugin_agent.nodes.WTA.agents.base_agent.agent import agent
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import (
    find_maximum_number_input,
)
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_csv_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_err_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import (
    write_summary_logging_file,
)
from plugin_agent.nodes.WTA.agents.base_agent.reflector import reflector
from plugin_agent.nodes.WTA.agents.base_agent.state_logger import state_logger
from plugin_agent.nodes.WTA.agents.base_agent.validator import validator
from plugin_agent.nodes.WTA.node_util import Browser_Util
from plugin_agent.nodes.WTA.agents.base_agent.script_util import append_playwright_script

logger = logging.getLogger(__name__)


def human_feedback(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> Tuple[str, Dict]:
    """Function that collects human feedback"""

    human_feedback = history[-1]["human"]
    state["current_node"] = "human_feedback"
    return "Human's feedback: " + human_feedback, state


def chat_message(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> Tuple[str, Dict]:
    """Function that collects chat message"""
    state["current_node"] = "chat_message"

    return "", state


def chat_output_formatter(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> Tuple[str, Dict]:
    """Function that collects chat message."""

    return "", state


def import_function(function_name: Union[str, None]):
    mod = "plugin_agent.nodes.custom_code"
    if isinstance(function_name, str) and hasattr(import_module(mod), function_name):
        func = getattr(import_module(mod), function_name)
        return func

    else:
        return None


####################################################################################################
# Please write you custom function you want to execute below this line
#
# IMPORTANT: The function should have the following signature:
#
# def example_function(history: List[Dict[str, Any]],
#                      request_body: Dict[str, Any],
#                      state: Dict[str, Any],
#                      extra: Dict[str, Any]) -> Tuple(str, Dict):
#     ...
#     return task_result, state
#
# The function should return only the task_result which must be serializable to string and state which must be serializable to dictionary


def example_function(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> Tuple[str, Dict]:
    logger.info(f"Current History: {history}")

    params = request_body.get("agentSpecificParameters")
    logger.info(f"Current Custom Function Params: {params}")
    logger.info(f"Current Extra: {extra}")

    task_result = "cutom function executed successfully"

    if state.get("custom_field"):
        task_result = str(state["custom_field"])

    return task_result, state


def abap_pseudo_code_loader(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> Tuple[str, Dict]:
    pseudo_code = request_body["agentSpecificParameters"]["pseudo_code"]

    return "TSD Requirements provided by the user:\n\n" + pseudo_code, state


def topic_loader(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> Tuple[str, Dict]:
    topic = request_body["agentSpecificParameters"]["topic"]

    return "Document topic suggestion provided by the user:\n\n" + topic, state


def sleeper_function(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> Tuple[str, Dict]:
    logger.info(f"Current History: {history}")

    params = request_body.get("agentSpecificParameters")
    logger.info(f"Current Custom Function Params: {params}")
    logger.info(f"Current Extra: {extra}")
    time.sleep(20)
    task_result = "cutom function executed successfully"

    if state.get("custom_field"):
        task_result = str(state["custom_field"])

    return task_result, state

###### guidewire test agent

def login_wta(
        history: List[Dict[str, Any]],
        request_body: Dict[str, Any],
        state: Dict[str, Any],
        extra: Dict[str, Any]) -> Tuple[str, Dict]:

    try:
        print("login_wta")
        begin_time = time.time()

        unique_tag = request_body.get("sessionId")
        state["unique_tag"] = unique_tag
        state["begin_time"] = begin_time

        if "center" in request_body.keys():
            center = request_body.get("center")
        else:
            center = "Google"

        bf = Browser_Util()
        bf.set_page()
        bf.set_type(node_type = center)

        print("before update: ", state)
        page = bf.get_page()

        user_input = request_body.get("userPrompt")
        # user_input = combine_multi_steps(user_input, unique_tag)
        # user_input = combine_search_steps(user_input, unique_tag)

        print("=======")
        print("User Input after combining steps: ", user_input)

        state.update({"page": page, "input": user_input, "step_index": 1, 'reflection': {'retry_count': 0} })

        # with open("./logging/_original_logging.txt", "a") as f:
        #     f.write("in login_wta done\n")
        write_logging_file("in login_wta done\n", unique_tag)
        # print("login_wta state", state.keys())

    except Exception as e:
        logger.warning(f"Exception in login_wta: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in login_wta: {''.join(traceback.TracebackException.from_exception(e).format())}", unique_tag)
        state["error_flag"] = True

    return "", state


def combine_multi_steps(input_string, unique_tag):
    # Split the input string into lines based on newline character
    steps = input_string.strip().split("\n")
    combined_steps = []
    assertion_steps = []
    input_actions = []
    step_counter = 1  # Initialize step counter

    try:
        for step in steps:
            step = step.strip()

            if step.lower().startswith('step'):
                try:
                    # Extract the content after "Step X."
                    step = step.split('. ', 1)[1]
                except IndexError:
                    step = step
            else:
                step = step

            if step.lower().startswith('assert'):
                # Combine all previous input actions if any
                if input_actions:
                    combined_steps.append(f"Step {step_counter}. " + ". ".join(input_actions))
                    input_actions = []
                    step_counter += 1

                # Collect assertion steps into a list
                step_content = step.split('. ', 1)[1] if '. ' in step else step
                assertion_steps.append(step_content)

            # elif step.lower().startswith("type") or step.lower().startswith("enter") or step.lower().startswith("input") or step.lower().startswith("select"):
            elif step.lower().startswith("type") or step.lower().startswith("enter") or step.lower().startswith("input"):
                # Combine all previous assertions if any
                if assertion_steps:
                    combined_steps.append(f"Step {step_counter}. " + ". ".join(assertion_steps) + ".")
                    assertion_steps = []
                    step_counter += 1

                # Collect consecutive type, enter, input and select steps into input_actions
                step_content = step.split('. ', 1)[1] if '. ' in step else step
                input_actions.append(step_content)

            else:
                # Handle any remaining input actions before processing other steps
                if input_actions:
                    if len(input_actions) == 1:
                        combined_steps.append(f"Step {step_counter}. " + ". ".join(input_actions))
                    else:
                        combined_steps.append(f"Step {step_counter}. AggregateType: " + ". ".join(input_actions))
                    input_actions = []
                    step_counter += 1

                # Handle any remaining assertions before processing other steps
                if assertion_steps:
                    combined_steps.append(f"Step {step_counter}. " + ". ".join(assertion_steps) + ".")
                    assertion_steps = []
                    step_counter += 1

                # Process non-assertion steps
                # if not any(step.lower().startswith(action) for action in ['assert', 'type', 'enter', 'input', 'select']) and "step by step" not in step:
                if not any(step.lower().startswith(action) for action in ['assert', 'type', 'enter', 'input']) and "step by step" not in step:
                    try:
                        # Extract the content after "Step X."
                        step_content = step.split('. ', 1)[1]
                    except IndexError:
                        step_content = step
                    # Add the non-assert step to the list and increment the counter
                    combined_steps.append(f"Step {step_counter}. {step_content}")
                    step_counter += 1
                else:
                    # Add other non-step lines
                    combined_steps.append(step)


        # Combine any remaining 'type', 'enter', and 'select' steps
        if input_actions:
            combined_steps.append(f"Step {step_counter}. " + ". ".join(input_actions))
            step_counter += 1

        # Check one last time if there are any remaining assertion steps to combine
        if assertion_steps:
            combined_steps.append(f"Step {step_counter}. " + ". ".join(assertion_steps) + ".")

        # with open("./logging/_original_logging.txt", "a") as f:
        #     f.write("in combine_multi_steps done\n")
        write_logging_file("in combine_multi_steps done\n", unique_tag)

    except Exception as e:
        logger.warning(f"Exception in combine_multi_steps: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in combine_multi_steps: {''.join(traceback.TracebackException.from_exception(e).format())}", unique_tag)

    # Join the combined steps back into a single string with newline characters
    return "\n".join(combined_steps).replace("..", ".")

def combine_search_steps(input_string, unique_tag):
    try:
    # Split the input string into lines based on newline character
        steps = input_string.strip().split("\n")
        combined_steps = []
        search_steps = []
        search_step_started = False
        step_counter = 1  # Initialize step counter

        for step in steps:
            step = step.strip()

            if "drop down" in step:
                step_idx = steps.index(step)
                if "Enter key" in steps[step_idx+2]:
                    search_step_started = True

            if search_step_started:
                # Extract the content of the step after "Step X."
                try:
                    step_content = step.split('. ', 1)[1]
                except IndexError:
                    step_content = step
                search_steps.append(step_content)
                if "Enter key" in step:
                    search_step_started = False
                    # Combine search steps into one search step
                    search_step_combined = '. '.join(search_steps) + '.'
                    combined_steps.append(f"Step {step_counter}. Search: {search_step_combined}")
                    search_steps = []
                    step_counter += 1
            else:
                if step.lower().startswith('step'):
                    try:
                        # Extract the content after "Step X."
                        step_content = step.split('. ', 1)[1]
                    except IndexError:
                        step_content = step
                    combined_steps.append(f"Step {step_counter}. {step_content}")
                    step_counter += 1
                else:
                    combined_steps.append(step)

        # Join the combined steps back into a single string with newline characters
        combined_string = "\n".join(combined_steps)

        # with open("./logging/_original_logging.txt", "a") as f:
        #     f.write("in combine_search_steps done\n")
        write_logging_file("in combine_search_steps done\n", unique_tag)

    except Exception as e:
        logger.warning(f"Exception in combine_search_steps: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in combine_search_steps: {''.join(traceback.TracebackException.from_exception(e).format())}", unique_tag)

    return combined_string

def call_inference_agent(
        history: List[Dict[str, Any]],
        request_body: Dict[str, Any],
        state: Dict[str, Any],
        extra: Dict[str, Any]) -> Tuple[str, Dict]:

    try:
        print("call_inference_agent state", state.keys())

        mx_step = find_maximum_number_input(state["input"])
        print("mx_step", mx_step)
        current_step = int(state["step_index"])

        if current_step == mx_step:
            print("end agent")
            state["prediction"]["action"] = "END"
        
        else:
        # page = BROWSER_FUNC.get_page()
            bf = Browser_Util()
            loop = bf.get_loop()

            print("chain and invoke start")

            result = loop.run_until_complete(agent(state))

            state["org_img"] = result["org_img"]
            state["img"] = result["img"]
            state["bboxes"] = result["bboxes"]
            state["prediction"] = result["prediction"]

            # with open("./logging/_original_logging.txt", "a") as f:
            #     f.write("in call_inference_agent done\n")
            write_logging_file("in call_inference_agent done\n", state['unique_tag'])
    except Exception as e:
        logger.warning(f"Exception in call_inference_agent: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in call_inference_agent: {''.join(traceback.TracebackException.from_exception(e).format())}", state['unique_tag'])
        state["error_flag"] = True

    print("chain and invoke done")

    return "", state

def call_tool_agent(
        history: List[Dict[str, Any]],
        request_body: Dict[str, Any],
        state: Dict[str, Any],
        extra: Dict[str, Any]) -> Tuple[str, Dict]:

    try:
        print("call_tool_agent state", state.keys())
        print(state["error_flag"])

        # page = BROWSER_FUNC.get_page()
        bf = Browser_Util()
        loop = bf.get_loop()

        test_step = state["input"].strip().split("\n")[int(state['step_index'])]
        append_playwright_script(state["unique_tag"], action="@", path=test_step, func="", paras="")

        print("call_tool_agent start")

        if state["prediction"]["action"].lower() == "press":
            result = loop.run_until_complete(press(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "select":
            result = loop.run_until_complete(select(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "click":
            result = loop.run_until_complete(click(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "type":
            result = loop.run_until_complete(fill_text(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "multipleclick":
            result = loop.run_until_complete(multiple_click(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "hover":
            result = loop.run_until_complete(hover(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "uploadfile":
            result = loop.run_until_complete(fileupload(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "doubleclick":
            result = loop.run_until_complete(double_click(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "clickndialog":
            result = loop.run_until_complete(click_n_dialog(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "aggregatetype":
            result = loop.run_until_complete(aggregate_type(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]

        elif state["prediction"]["action"].lower() == "search":
            result = loop.run_until_complete(search(state))
            state["observation"] = result["observation"]
            state["validation"] = result["validation"]
        print("call_tool_agent done")
        # with open("./logging/_original_logging.txt", "a") as f:
        #     f.write("in call_tool_agent done\n")
        write_logging_file("in call_tool_agent done\n", state['unique_tag'])
        time.sleep(3)
    except Exception as e:
        logger.warning(f"Exception in call_tool_agent: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in call_tool_agent: {''.join(traceback.TracebackException.from_exception(e).format())}", state['unique_tag'])
        state["error_flag"] = True

    return "", state

def call_validator(
        history: List[Dict[str, Any]],
        request_body: Dict[str, Any],
        state: Dict[str, Any],
        extra: Dict[str, Any]) -> Tuple[str, Dict]:

    try:
        print("call_validator state", state.keys())

        print("step_index", state["step_index"])

        # page = BROWSER_FUNC.get_page()
        bf = Browser_Util()
        loop = bf.get_loop()

        print("call_validator start")
        # print("------")
        # print(state["validation"])

        result = loop.run_until_complete(validator(state))

        state["step_index"] = result["step_index"]
        state["reflection"] = result["reflection"]
        state["validation"] = result["validation"]
        state["prediction"] = result["prediction"]

        print("call_validator done")
        # with open("./logging/_original_logging.txt", "a") as f:
        #     f.write("in call_validator done\n")
        write_logging_file("in call_validator done\n", state['unique_tag'])

    except Exception as e:
        logger.warning(f"Exception in call_validator loop: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in call_validator: {''.join(traceback.TracebackException.from_exception(e).format())}", state['unique_tag'])
        state["error_flag"] = True

    return "", state

# def call_scratchpad(
#         history: List[Dict[str, Any]],
#         request_body: Dict[str, Any],
#         state: Dict[str, Any],
#         extra: Dict[str, Any]) -> Tuple[str, Dict]:

#     try:
#         print("call_scratchpad state", state.keys())

#         print("step_index", state["step_index"])

#         # page = BROWSER_FUNC.get_page()
#         bf = Browser_Util()
#         loop = bf.get_loop()

#         print("call_scratchpad start")

#         result = loop.run_until_complete(state_logger(state))

#         state["scratchpad"] = result["scratchpad"]
#         state["action_script_list"] = result["action_script_list"]

#         # with open("./logging/_original_logging.txt", "a") as f:
#         #     f.write("in call_scratchpad done\n")
#         write_logging_file("in call_scratchpad done\n", state['unique_tag'])

#     except Exception as e:
#         logger.warning(f"Exception in call_scratchpad loop: {''.join(traceback.TracebackException.from_exception(e).format())}")
#         write_err_logging_file(f"Exception in call_scratchpad: {''.join(traceback.TracebackException.from_exception(e).format())}", state['unique_tag'])
#     print("call_scratchpad done")

#     return "", state

def call_reflector(
        history: List[Dict[str, Any]],
        request_body: Dict[str, Any],
        state: Dict[str, Any],
        extra: Dict[str, Any]) -> Tuple[str, Dict]:
    try:
        print("call_reflector state", state.keys())

        # page = BROWSER_FUNC.get_page()
        bf = Browser_Util()
        loop = bf.get_loop()

        print("call_reflector start")

        result = loop.run_until_complete(reflector(state))
        state["reflection"] = result["input"]

        print("call_reflector done")
        # with open("./logging/_original_logging.txt", "a") as f:
        #     f.write("in call_reflector done\n")
        write_logging_file("in call_reflector done\n", state['unique_tag'])

    except Exception as e:
        logger.warning(f"Exception in call_reflector loop: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in reflector: {''.join(traceback.TracebackException.from_exception(e).format())}", state['unique_tag'])

    return "", state

def agent_loop_decision(state: Dict[str, Any]):
    action = state["prediction"]["action"]
    arg = state["prediction"]["args"]
    step_index = state["step_index"]
    if action == "END":
        return 'node_exit_point'
    if action == "retry":
        return "inference_agent"
    if "Assert" in action:
        return "validator"
    return 'tool_agent'

def tool_loop_decision(state: Dict[str, Any]):
    action = state["prediction"]["action"]
    error_flag = state["error_flag"]
    if error_flag:
        return "node_exit_point"
    else:
        if action.lower() == 'click' or action.lower() == 'doubleclick':
            if not state['prediction']['validation_flag']:
                return 'validator'
            else:
                return 'inference_agent'
        else:
            return "validator"

def validator_loop_desicion(state):
    action = state["prediction"]["action"]
    error_flag = state["error_flag"]
    if error_flag:
        return "node_exit_point"
    else:
        if 'yes' in state['validation']['validation_result'].lower().strip():
            if action == "Click" or action == "DoubleClick":
                return 'tool_agent'
            else:
                return 'inference_agent'
        else:
            # return 'reflector'
            retry_count = state['reflection']['retry_count']
            if retry_count == 1:
                print(">>>>>> retry 1st time <<<<<<<<")
                return 'inference_agent'
            elif retry_count == 2:
                print(">>>>>> retry 2nd time <<<<<<<<")
                return 'reflector'
            else:
                print(">>>>>> retry no more <<<<<<<<")
                return 'inference_agent'

def node_exit_point(
    history: List[Dict[str, Any]],
    request_body: Dict[str, Any],
    state: Dict[str, Any],
    extra: Dict[str, Any],
) -> tuple[str, dict]:
    try:
        print("-------- Exit Point ----------")

        # page = BROWSER_FUNC.get_page()
        # loop = BROWSER_FUNC.get_loop()
        #
        # try:
        #     result = loop.run_until_complete(await page.close())
        # except Exception as e:
        #     logger.warning(f"Exception in call_validator loop: {e}")
        unique_tag = state["unique_tag"]

        begin_time = state["begin_time"]
        end_time = time.time()
        length_all = end_time - begin_time
        write_logging_file(f"Total running time: {length_all} seconds.\n", unique_tag)
        write_summary_logging_file(unique_tag)

        # calculate status: fail or success
        mx_step = find_maximum_number_input(state['input'])
        if int(state['step_index']) == int(mx_step):
            state['status'] = 'Completed'
            write_logging_file(f"All {mx_step} steps have been successfully finished.\n", unique_tag)
        else:
            state['status'] = 'Failed with error'
            write_logging_file(f"Testing fails at step {state['step_index']}\n", unique_tag)

        write_csv_logging_file(unique_tag, state['status'])
        write_logging_file("in node_exit_point done\n", unique_tag)

        bf = Browser_Util()
        loop = bf.get_loop()
        bf = bf.reset_state()

    except Exception as e:
        unique_tag = state["unique_tag"]
        logger.warning(f"Exception in node_exit_point loop: {''.join(traceback.TracebackException.from_exception(e).format())}")
        write_err_logging_file(f"Exception in node_exit_point: {''.join(traceback.TracebackException.from_exception(e).format())}", unique_tag)

    return "", state
