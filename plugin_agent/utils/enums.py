from enum import Enum
from enum import EnumMeta
from functools import partial

# from crewai.process import Process
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph

from plugin_agent.utils.pg_checkpointer import create_pg_checkpointer


class EnumValidator(EnumMeta):
    def validate(cls, name: str):
        if name.upper() in cls.__members__:
            return True
        else:
            raise NotImplementedError(
                f"{name} is not implemented, currently only {[member.lower() for member in cls.__members__.keys()]} is/are implemented"
            )

    def get(cls, name: str):
        if cls.validate(name):
            return cls.__members__[name.upper()].value


class GraphTypes(Enum, metaclass=EnumValidator):
    WORKFLOW = "workflow"


class GraphBase(Enum, metaclass=EnumValidator):
    STATEGRAPH = StateGraph


class GraphCheckpointer(Enum, metaclass=EnumValidator):
    POSTGRES = partial(lambda: create_pg_checkpointer())
    SQLITE = partial(lambda: SqliteSaver.from_conn_string("db.sqlite"))
    MEMORY = partial(lambda: MemorySaver())
    #  by using partial Enum is tricked to not consider values as methods


# class CrewAIProcessType(Enum, metaclass=EnumValidator):
#     HIERARCHICAL = Process.hierarchical
#     SEQUENTIAL = Process.sequential
