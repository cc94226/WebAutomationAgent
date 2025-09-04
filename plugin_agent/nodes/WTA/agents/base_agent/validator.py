import base64
import time

from langchain.prompts import HumanMessagePromptTemplate
from langchain.prompts import PromptTemplate
from langchain.prompts import SystemMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompts.image import ImagePromptTemplate

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import (
    calculate_input_img_text_tokens,
)
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import calculate_text_tokens
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import cf_llm
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import (
    format_descriptions_textlabels,
)
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file, save_screenshot
from plugin_agent.nodes.WTA.agents.base_agent.base_agent_prompt import Assert_prompt
from plugin_agent.nodes.WTA.agents.base_agent.base_agent_prompt import validator_prompt


async def validator(state):
    """
        Validate intermediate results and increase step index.
        This is a double check for agent reasoning.
    """
    print('-------------Call Validator-------------')

    start = time.time()
    current_step_index = int(state["step_index"])

    action = state["prediction"]["action"]
    # if action == 'Click':

    #     validation_prompt = ChatPromptTemplate.from_messages(
    #         [
    #             SystemMessagePromptTemplate(prompt=[PromptTemplate(input_variables=[], template=validator_prompt)]),
    #             HumanMessagePromptTemplate(prompt=[PromptTemplate(input_variables=['input', 'step_index'],
    #                                                               template='Here is the testing process:\n {input}\nThe current step is: {step_index}.')]),
    #             HumanMessagePromptTemplate(prompt=[PromptTemplate(input_variables=[],
    #                                                               template='Below is the screenshot of execution.\n Tip: Be careful to figure out if the exact expected field of the current step has been correctly interacted with next to the labeled text line.')]),
    #             HumanMessagePromptTemplate(prompt=[
    #                 ImagePromptTemplate(input_variables=['img'], template={'url': 'data:image/png;base64,{img}'}),
    #                 PromptTemplate(input_variables=['validation_bboxes'], template='For validation on Click action, below are short descriptions and types for all the interactable elements (with corresponding numerical labels) on the web page. For each element, the description is on the left, the type is on the right. \nNote: You can refer to the description and type for each element when checking whether the execution matches with the current step.\n{validation_bboxes}')]),

    #         ]
    #     )

    #     validation_chain = (
    #             validation_prompt
    #             | cf_llm()
    #             | StrOutputParser()
    #     )

    #     response = await validation_chain.ainvoke(
    #         {
    #             "input": state['input'],
    #             "step_index": state['step_index'],
    #             "img": state['validation']['validation_img'],
    #             "validation_bboxes": state['validation']['validation_bboxes']
    #         }
    #     )

    #     print('Original validation result - ', response)

    #     validation_img = state['validation']['validation_img']

    #     # calculate input tokents
    #     values_dict = {
    #         'step_index': state['step_index'],
    #         'validation_bboxes': state['validation']['validation_bboxes'],
    #         'input': state['input']
    #     }
    #     total_input_counter = calculate_input_img_text_tokens(validation_prompt, values_dict)
    #     write_logging_file(f"Input Tokens for Validator at step {state['step_index']}: {total_input_counter}\n", state['unique_tag'], 'token_logging.txt')
    #     # calculate output tokents
    #     text_output_counter = calculate_text_tokens(response)
    #     write_logging_file(f"Ouput Tokens for Validator at step {state['step_index']}: {text_output_counter}\n", state['unique_tag'], 'token_logging.txt')

    #     response_idx = response.find('Result:')
    #     if response_idx == -1:
    #         evidence = 'Cannot parse the LLM output.'
    #         response = 'No'
    #     else:
    #         evidence = response[:response_idx].strip()
    #         response = response[response_idx + len('Result:'):]


    # elif action in ['AggregateType', 'DoubleClick', 'MultipleClick', 'Press', 'Type', 'Select', 'Hover', 'Uploadfile', 'ClickNDialog', 'Search']:
    if action != "Assert":
        validation_img = state['validation']['validation_img']
        evidence = ''
        response = 'Yes'

    elif action == "Assert":
        validation_prompt = ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate(prompt=[PromptTemplate(input_variables=[], template=Assert_prompt)]),
                HumanMessagePromptTemplate(prompt=[
                    PromptTemplate(input_variables=['input', 'step_index'],
                        template='Review the following test process:\n{input}\nYou are currently on step: {step_index}.')
                ]),
                HumanMessagePromptTemplate(prompt=[
                    ImagePromptTemplate(input_variables=['img'], template={'url': 'data:image/png;base64,{img}'}),
                    PromptTemplate(input_variables=['bbox_descriptions'], template='Below is a list of descriptions for all the text label elements (with corresponding numerical labels) on the web page. For each element, there is a unique numerical label identifier, followed by two properties in sequence: text, role. \nNote: You can refer to the descriptions for each element when choosing the expected field.\n{bbox_descriptions}')
                ]),
            ]
        )

        validation_chain = (format_descriptions_textlabels
                | validation_prompt
                | cf_llm()
                | StrOutputParser()
        )

        response = await validation_chain.ainvoke(
            {
                "input": state['input'],
                "step_index": state['step_index'],
                "img": state['img'],
                "bboxes": state['bboxes']
            }
        )

        print('Original validation result - ', response)

        validation_img = state['img']

        # calculate input tokents
        values_dict = {
            'step_index': state['step_index'],
            'bbox_descriptions': format_descriptions_textlabels(state)['bbox_descriptions'],
            'input': state['input']
        }
        total_input_counter = calculate_input_img_text_tokens(validation_prompt, values_dict)
        write_logging_file(f"Input Tokens for Assert at step {state['step_index']}: {total_input_counter}\n", state['unique_tag'], 'token_logging.txt')
        # calculate output tokents
        text_output_counter = calculate_text_tokens(response)
        write_logging_file(f"Ouput Tokens for Asssert at step {state['step_index']}: {text_output_counter}\n", state['unique_tag'], 'token_logging.txt')

        response_idx = response.find('Result:')
        if response_idx == -1:
            evidence = 'Cannot parse the LLM output.'
            response = 'No'
        else:
            evidence = response[:response_idx].strip()
            response = response[response_idx + len('Result:'):]
    else:
        time.sleep(1)
        validation_img = state['validation']['validation_img']
        evidence = ''
        response = 'No'

    prediction = state["prediction"]
    prediction['validation_flag'] = True

    if state['reflection'] is None:
        print("initilize retry count")
        retry_count = 0
    else:
        retry_count = state['reflection']['retry_count']
        print("get retry count", retry_count)


    if action != "Assert":
        if 'yes' in response.lower().strip():
            current_step_index += 1
            retry_count = 0
        else:
            retry_count += 1

        print("store retry count", retry_count)
    else:
        if 'yes' in response.lower().strip():
            current_step_index += 1
            retry_count = 0
        else:
            error_message = f"Assertion is [No] at step {current_step_index}."
            raise Exception(error_message)

    end = time.time()
    length = end - start
    # write_logging_file(f"Validation Node at step {state['step_index']}: {length} seconds\n", state['unique_tag'])

    save_screenshot(img=validation_img, tag=state['unique_tag'], step_index=state['step_index'])

    return {"step_index": str(current_step_index),
            "validation": {"evidence": evidence, "validation_result": response, "validation_img": validation_img},
            "prediction": prediction,
            "reflection": {"retry_count": retry_count}
            }
