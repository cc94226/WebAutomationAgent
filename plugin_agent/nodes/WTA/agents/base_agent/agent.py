import base64
import os
import time

from langchain.prompts import HumanMessagePromptTemplate
from langchain.prompts import PromptTemplate
from langchain.prompts import SystemMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompts.image import ImagePromptTemplate
from langchain_core.runnables import RunnablePassthrough

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import annotate
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import (
    calculate_input_img_text_tokens,
)
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import calculate_text_tokens
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import cf_llm
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import format_descriptions
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import mark_page
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import parse
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import save_screenshot
from plugin_agent.nodes.WTA.agents.base_agent.base_agent_prompt import (
    base_agent_system_prompt,
)

from PIL import Image  
import io  
  
def is_valid_base64_image(data: str) -> bool:  
    # Check if the data is a valid base64 string  
    try:  
        # Decode the base64 string  
        image_data = base64.b64decode(data, validate=True)  
    except (base64.binascii.Error, ValueError):  
        return False  
  
    # Check if the decoded data is a valid image  
    try:  
        image = Image.open(io.BytesIO(image_data))  
        image.verify()  # This will raise an exception if the image is not valid  
    except (IOError, SyntaxError):  
        return False  
  
    # If both checks pass, the data is a valid base64 encoded image  
    return True

# -------------- Non-actions ----------------
async def agent(state):
    print('-------------Call Agent-------------')
    start = time.time()
    # print('agent node input ', state['input'])
    print()

    # def encode_image(image_path):
    #     with open(image_path, "rb") as image_file:
    #         return base64.b64encode(image_file.read()).decode('utf-8')
        
    # image_path = "./temp.png"

    # # Getting the base64 string
    # base64_image = encode_image(image_path)

    # if is_valid_base64_image(base64_image):  
    #     print("======Valid base64 image data======")  
    # else:  
    #     print("======Invalid base64 image data====") 
    # state['img'] = base64_image

    prompt_template= ChatPromptTemplate.from_messages(
        [
            SystemMessagePromptTemplate(prompt=[PromptTemplate(input_variables=[], template=base_agent_system_prompt)]),
            # MessagesPlaceholder(variable_name='scratchpad'),
            HumanMessagePromptTemplate(prompt=[
                PromptTemplate(input_variables=['step_index'], template="You are currently in the step of '{step_index}'."),
                PromptTemplate(input_variables=[], template='Observation: Below is the screenshot based on which your will give your Thought and Action. You need to CAREFULLY locate it with numerical label and then give the thought on the corresponding action on it. \nThink step by step'),
                ImagePromptTemplate(input_variables=['img'], template={'url': 'data:image/png;base64,{img}'}),
                # PromptTemplate(input_variables=['bboxes'], template='Below is a list of all the interactable elements (with corresponding numerical labels) on the web page.\n{bboxes}'),
                PromptTemplate(input_variables=['bbox_descriptions'], template='Below is a list of descriptions for all the interactable elements (with corresponding numerical labels) on the web page. For each element, there is a unique numerical label identifier, followed by two properties in sequence: text, type. \nNote: You can refer to the descriptions for each element when choosing the expected field.\n{bbox_descriptions}'),
                PromptTemplate(input_variables=['input'], template='Below is the input TEST CASE:\n{input}')
            ])
        ]
    )


    chain = annotate | RunnablePassthrough.assign(
        prediction=format_descriptions | prompt_template | cf_llm() | StrOutputParser() | parse
    )


    result = await chain.ainvoke(state)

    result['prediction']['validation_flag'] = False

    if 'Assert' in result['prediction']['action']:
        page = state["page"]
        marked_page_assert = await mark_page.with_retry().ainvoke(page, useRandomColor= True, isInteractive= False)
        result['bboxes'] = marked_page_assert["bboxes"]
        result['img'] = marked_page_assert["img"]

    # calculate input tokents
    values_dict = {
        'step_index': state['step_index'],
        'bbox_descriptions': format_descriptions(result)['bbox_descriptions'],
        'input': state['input']
    }
    total_input_counter = calculate_input_img_text_tokens(prompt_template, values_dict)
    write_logging_file(f"Input Tokens for Agent at step {state['step_index']}: {total_input_counter}\n", state['unique_tag'], 'token_logging.txt')
    # calculate output tokents
    text_output_counter = calculate_text_tokens(result['prediction']['original_text'])
    write_logging_file(f"Ouput Tokens for Agent at step {state['step_index']}: {text_output_counter}\n", state['unique_tag'], 'token_logging.txt')

    end = time.time()
    length = end - start
    write_logging_file(f"Agent Node at step {state['step_index']}: {length} seconds\n", state['unique_tag'])

    save_screenshot(img=result['img'], tag=state['unique_tag'], step_index=state['step_index'])

    # with open(f"{SCREENSHOT_DIR}/{state['unique_tag']}/{state['step_index']}_agent.png", "wb") as fh:
    #     fh.write(base64.b64decode())

    return {**state, **result}
