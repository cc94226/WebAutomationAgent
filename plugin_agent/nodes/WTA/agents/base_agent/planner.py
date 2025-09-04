import time

from langchain.prompts import HumanMessagePromptTemplate
from langchain.prompts import PromptTemplate
from langchain.prompts import SystemMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import cf_llm
from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file
from plugin_agent.nodes.WTA.agents.base_agent.base_agent_prompt import planner_prompt


async def planner(state):
    print('-------------Call Planner-------------')
    start = time.time()
    planner_chain_prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessagePromptTemplate(prompt=[PromptTemplate(input_variables=[], template=planner_prompt)]),
            HumanMessagePromptTemplate(prompt=[PromptTemplate(input_variables=['original_test_process'],
                                                                template='Here is the original testing process template:\n {original_test_process}.')]),
            HumanMessagePromptTemplate(prompt=[PromptTemplate(input_variables=['user_details_input'],
                                                                template='Here is the descriptive text:\n {user_details_input}.')]),

        ]
    )

    planner_chain = (
            planner_chain_prompt
            | cf_llm()
            | StrOutputParser()
    )

    response = await planner_chain.ainvoke(
        {
            "original_test_process": state['raw_user_input'],
            "user_details_input": state['raw_user_details_input'],
        }
    )

    response_idx = response.find('New Input')

    if response_idx == -1:
        response = 'No planner output from the agent'
    else:
        response = response[response_idx + len('New Input'):]

    print('final planner response', response)

    end = time.time()
    length = end - start
    write_logging_file(f"Planner Node: {length} seconds\n", state['unique_tag'])

    return {"input": response}
