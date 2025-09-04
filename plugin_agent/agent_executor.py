import logging
from functools import partial
from importlib import import_module
from textwrap import dedent
from typing import Any
from typing import Dict
from typing import List
from typing import Literal
from typing import Optional
from typing import Tuple
from typing import Union

# from crewai import Agent
# from crewai import Crew
# from crewai import Task
from langchain_openai.chat_models import AzureChatOpenAI
from pydantic import BaseModel

# from plugin_agent.agents.tools import import_tool
# from plugin_agent.utils.enums import CrewAIProcessType
from plugin_agent.utils.llm_utils import get_llm
from plugin_agent.utils.utils import format_messages
from plugin_agent.utils.utils import off_telemetry
from utils.logger import construct_message

logger = logging.getLogger(__name__)
off_telemetry()


class CustomCodeConfig(BaseModel):
    function_name: str = ""
    extra: Dict[str, Any] = {}


class SimpleLLMConfig(BaseModel):
    model: str = ""
    temperature: float = 0.3
    memory_buffer: int = None
    extra: Dict[str, Any] = {}


# class CrewAiTaskConfig(BaseModel):
#     description: str = ""
#     expected_output: Optional[str] = None
#     memory_buffer: Optional[int] = None
#     extra: Dict[str, Any] = {}


# class CrewAiAgentConfig(BaseModel):
#     role: str = ""
#     goal: str = ""
#     tools: List[Any] = None
#     llm: SimpleLLMConfig = {}
#     task: CrewAiTaskConfig = {}
#     backstory: str = ""
#     verbose: bool = True
#     allow_delegation: bool = False
#     memory_buffer: int = None
#     extra: Dict[str, Any] = {}


# class CrewAICrewConfig(BaseModel):
#     agents: List[CrewAiAgentConfig] = []
#     process_type: Literal["hierarchical", "sequential"] = "hierarchical"
#     memory_buffer: int = None
#     extra: Dict[str, Any] = {}


class AgentExecutor:
    def __init__(
        self,
        # framework: Literal["llm", "crewai-crew", "crewai-agent", "custom"],
        # config: Union[CrewAiAgentConfig, CrewAICrewConfig, SimpleLLMConfig] = {},
        framework: Literal["llm", "custom"],
        config: Union[SimpleLLMConfig] = {},
    ):
        self.framework = framework
        self.config = config
        self.executor = self._create_agent()

    def _create_agent(
        self,
    ) -> Union[
        AzureChatOpenAI,
        List[Dict[Literal["agent", "task"], Any]],
        Dict[Literal["agent", "task"], Any],
        None,
    ]:
        if self.framework == "llm":
            conf = SimpleLLMConfig(**self.config)
            return get_llm(
                deployment_name=conf.model.lower(), temperature=conf.temperature, **conf.extra
            )

        # elif self.framework == "crewai-crew":
        #     agents = []
        #     for agent_config in self.config["agents"]:
        #         conf = CrewAiAgentConfig(**agent_config)
        #         llm = get_llm(
        #             deployment_name=conf.llm.model.lower(),
        #             temperature=conf.llm.temperature,
        #             **conf.llm.extra,
        #         )
        #         agent = Agent(
        #             role=conf.role,
        #             goal=conf.goal,
        #             tools=import_tool(conf.tools),
        #             llm=llm,
        #             verbose=conf.verbose,
        #             allow_delegation=conf.allow_delegation,
        #             backstory=conf.backstory,
        #             **conf.extra,
        #         )
        #         agents.append({"agent": agent, "task": conf.task})

        #     return agents

        # elif self.framework == "crewai-agent":
        #     conf = CrewAiAgentConfig(**self.config)
        #     llm = get_llm(
        #         deployment_name=conf.llm.model.lower(),
        #         temperature=conf.llm.temperature,
        #         **conf.llm.extra,
        #     )
        #     agent = Agent(
        #         role=conf.role,
        #         goal=conf.goal,
        #         tools=import_tool(conf.tools),
        #         llm=llm,
        #         verbose=conf.verbose,
        #         allow_delegation=conf.allow_delegation,
        #         backstory=conf.backstory,
        #         **conf.extra,
        #     )

        #     return {"agent": agent, "task": conf.task}

        elif self.framework == "custom":
            conf = CustomCodeConfig(**self.config)
            mod = "plugin_agent.nodes.custom_code"
            func = getattr(import_module(mod), conf.function_name)
            func = partial(func, extra=conf.extra)

            return func

    # @staticmethod
    # def _crewai_create_task(
    #     task: str,
    #     read_from_key: str,
    #     history: str = "",
    #     bind_to_agent: Agent = None,
    #     expected_output: str = None,
    #     **kwargs,
    # ) -> Task:
    #     prompt = f"""Your task is to {task},\n\nHere is the most relevant context
    #             that you must keep it in mind when executing the task.\n\n{history}"""

    #     if read_from_key == "messages":
    #         prompt = f"""Your task is to {task},\n\nHere is the current conversation history
    #                      that you must keep it in mind when executing the task.\n\n{history}"""

    #     if not expected_output:
    #         expected_output = "Well reasoned answer that alligns with formating instructions"

    #     task = Task(
    #         description=dedent(prompt),
    #         expected_output=dedent(expected_output),
    #         agent=bind_to_agent,
    #         **kwargs,
    #     )

    #     return task

    def run(
        self,
        task: str,
        memory_buffer_size: int,
        request_body: Dict[str, Any],
        state: Dict[str, Any] = None,
        read_from_key: str = "messages",
    ) -> Tuple[str, Dict, str]:
        if self.framework == "llm":
            history = state[read_from_key]
            if task != "":
                task = format_messages([{"human": task}])

            formatted_prompt = f"You are AI assistant. Given the following context: \n{str(history)}\nAnswer the following question:{task}\nai:"

            if read_from_key == "messages":
                formatted_history = format_messages(history, size_of_buffer=memory_buffer_size)
                formatted_prompt = f"You are AI assistant. Given following conversation with a human answer the following question: \n{formatted_history}\n{task}\nai:"

            return (self.executor.invoke(formatted_prompt).content, state, task)

        # elif self.framework == "crewai-crew":
        #     agents = []
        #     tasks = []
        #     tasks_descriptions = []
        #     history = state[read_from_key]
        #     formatted_history = str(history)

        #     if read_from_key == "messages":
        #         formatted_history = format_messages(history, size_of_buffer=memory_buffer_size)

        #     for agent_dict in self.executor:
        #         tasks_descriptions.append(agent_dict["task"].description)
        #         task = self._crewai_create_task(
        #             agent_dict["task"].description,
        #             read_from_key,
        #             formatted_history,
        #             bind_to_agent=agent_dict["agent"],
        #             expected_output=agent_dict["task"].expected_output,
        #             **agent_dict["task"].extra,
        #         )
        #         agents.append(agent_dict["agent"])
        #         tasks.append(task)

        #     self.executor = Crew(
        #         agents=agents,
        #         tasks=tasks,
        #         process=CrewAIProcessType.get(self.config["process_type"]),
        #         manager_llm=get_llm(deployment_name="gpt-4o", temperature=0.3),
        #         **self.config.get("extra", {}),
        #     )

        #     return (self.executor.kickoff().raw, state, ", ".join(tasks_descriptions))

        # elif self.framework == "crewai-agent":
        #     history = state[read_from_key]
        #     formatted_history = str(history)
        #     if read_from_key == "messages":
        #         formatted_history = format_messages(history, size_of_buffer=memory_buffer_size)

        #     task = self.executor["task"]
        #     task = self._crewai_create_task(
        #         task.description,
        #         read_from_key,
        #         formatted_history,
        #         bind_to_agent=None,
        #         expected_output=task.expected_output,
        #         **task.extra,
        #     )
        #     self.executor = self.executor["agent"]

        #     return (self.executor.execute_task(task), state, task.description)

        elif self.framework == "custom":
            logger.info(
                construct_message(
                    {
                        "Step": "CustomCode",
                        "Info": f"Running custom code {self.executor.func.__name__}",
                    }
                )
            )
            return (*self.executor(state["messages"], request_body, state), "")
