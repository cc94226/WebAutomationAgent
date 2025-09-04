import time

from langchain.prompts import HumanMessagePromptTemplate
from langchain.prompts import PromptTemplate
from langchain.prompts import SystemMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompts.image import ImagePromptTemplate

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import cf_llm
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.base_agent_prompt import reflector_prompt


async def reflector(state):
    """
        Reflect to the fail step and revise the prompt.
        This is an agent reasoning for solving the fail test steps.
    """
    print('--------------------------------Call Reflection----------------------------------')
    start = time.time()
    current_step_index = int(state["step_index"])
    print(current_step_index)


    action = state["prediction"]["action"]

    if action in ['Click', 'DoubleClick', 'Type', 'Select', 'Hover']:

        reflection_prompt = ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate(prompt=[PromptTemplate(input_variables=[], template=reflector_prompt)]),
                HumanMessagePromptTemplate(prompt=[PromptTemplate(input_variables=['input', 'step_index'],
                                                                  template='Here is the testing process:\n {input}\nThe current step is: {step_index}.')]),
                HumanMessagePromptTemplate(prompt=[PromptTemplate(input_variables=[],
                                                                  template='Below is the screenshot of execution.\n Tip: please refer to the screenshot and then revise the current failed step')]),
                HumanMessagePromptTemplate(prompt=[ImagePromptTemplate(input_variables=['img'], template={'url': 'data:image/png;base64,{img}'})]),
                HumanMessagePromptTemplate(prompt=[PromptTemplate(input_variables=['validation_result', 'evidence'],
                                                                  template='To check if the requirement of the current step has been executed correctly in the given screenshot, a validation process has been executed. Here is the validation result for the current step:\n {validation_result}\n and The evidence is: {evidence}. You can revise the current failed step based on the validation result.')]),

            ]
        )

        reflection_chain = (
                reflection_prompt
                | cf_llm()
                | StrOutputParser()
        )
        response = await reflection_chain.ainvoke(
            {
                "input": state['input'],
                "step_index": state['step_index'],
                "img": state['validation']['validation_img'],
                "validation_result": state['validation']['validation_result'],
                "evidence": state['validation']['evidence'],
            }
        )

        print('Original reflection result - ', response) # The data type of response is string

        response_idx = response.find('New Input')

        if response_idx == -1:
            response = 'No reflection from the agent'
        else:
            response = response[response_idx + len('New Input'):]

    else:
        time.sleep(3)
        response = 'No reflection from the agent'

    end = time.time()
    length = end - start
    write_logging_file(f"Reflector Node at step {state['step_index']}: {length} seconds\n", state['unique_tag'])

    return {"input": response}
