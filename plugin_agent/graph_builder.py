import logging
from functools import partial
from importlib import import_module
from typing import Any
from typing import Dict
from typing import List
from typing import Literal
from typing import Union

from langgraph.graph import END
from langgraph.graph import StateGraph
from langgraph.graph.graph import CompiledGraph

from plugin_agent.nodes.custom_routers import import_custom_router
from plugin_agent.state import state_values
from plugin_agent.utils.enums import GraphBase
from plugin_agent.utils.enums import GraphCheckpointer
from plugin_agent.utils.enums import GraphTypes
from plugin_agent.utils.utils import get_initial_state

logger = logging.getLogger(__name__)


class GraphBuilder:
    """Class used to create LangGraph Graphs from a configuration file."""

    def __init__(self, config: Dict, request_body: Dict, debug=False) -> None:
        self.config = config
        self.graph = self._get_base_graph()
        self.debug = debug
        self.request_body = request_body
        self.user_prompt = request_body.get("userPrompt")

    def _get_type(self) -> Union[str, None]:
        config_type = self.config["type"]

        if GraphTypes.validate(config_type):
            return config_type

    def _get_state(self) -> Union[Dict, None]:
        mod = import_module(f"plugin_agent.state")
        graph_schema = self.config["stateSchema"]
        if graph_schema == "":
            graph_schema = "BaseState"

        graph_state = getattr(mod, graph_schema)
        return graph_state

    def get_initial_state(self, timestamp: str, correlation_id: str, session_id: str) -> Dict:
        graph_state = self._get_state()
        initial_state = get_initial_state(
            graph_state,
            state_values=state_values,
            timestamp=timestamp,
            correlation_id=correlation_id,
            session_id=session_id,
        )

        if self.user_prompt and self.user_prompt not in ["string", ""]:
            initial_state["messages"].append({"human": self.user_prompt})
        return initial_state

    def _get_nodes(self) -> List[str]:
        nodes = self.config["nodes"]
        return nodes

    def _get_base_graph(self) -> Union[StateGraph, None]:
        graph_type = self.config["stateType"]
        if GraphBase.validate(graph_type):
            graph = GraphBase.get(graph_type)
            return graph(self._get_state())

    def _add_custom_agents(self, node: Any, node_name: str) -> Any:
        try:
            for agent_conf in self.config["agents"]:
                if agent_conf["bind_to_node"] == node_name:
                    cleaned_agent_conf = {k: v for k, v in agent_conf.items() if v is not None}
                    agent_framework = cleaned_agent_conf.pop("framework")
                    node = partial(
                        node,
                        node_name=node_name,
                        agent_framework=agent_framework,
                        agent_conf=cleaned_agent_conf,
                        debug=self.debug,
                        request_body=self.request_body,
                        write_to=cleaned_agent_conf.get("write_to"),
                        read_from=cleaned_agent_conf.get("read_from"),
                    )

        except KeyError:
            logger.warning("No custom agents defined")

        return node

    def _add_nodes(self, graph: StateGraph) -> StateGraph:
        nodes = self._get_nodes()
        for node_name in nodes:
            mod = import_module("plugin_agent.nodes.nodes")
            try:
                node = getattr(mod, node_name)
            except AttributeError:
                node = getattr(mod, "base_node")

            node = self._add_custom_agents(node, node_name)
            graph.add_node(node_name, node)

        return graph

    def _set_entry_point(self, graph: StateGraph) -> StateGraph:
        graph.set_entry_point(self.config["startingPoint"])
        return graph

    def _add_edges(self, graph: StateGraph) -> StateGraph:
        edges = self.config["routes"]
        for edge in edges:
            if isinstance(edge[1], Dict):
                if len(edge) > 2:
                    graph = self._add_conditional_edges(graph, edge[0], edge[1], edge[2])
                else:
                    self._add_conditional_edges(graph, edge[0], edge[1])
            elif isinstance(edge[1], list):
                graph = self._add_conditional_edges_function(graph, edge[0], edge[1])
            elif isinstance(edge[1], str):
                if "END" not in edge:
                    graph.add_edge(edge[0], edge[1])
                else:
                    graph.add_edge(edge[0], END)

        return graph

    def _add_conditional_edges(
        self,
        graph: StateGraph,
        node: str,
        edge: List[Dict[str, str]],
        custom_decision_func: Union[Any, None] = None,
    ) -> StateGraph:
        runnable_mod = import_module("plugin_agent.nodes.nodes")
        runnable = getattr(runnable_mod, "base_router_node")

        routing_nodes = {}
        routing_conditions = {}

        for routing_node in edge:
            routing_nodes[routing_node] = routing_node
            routing_conditions[routing_node] = edge[routing_node]

        router = None
        if custom_decision_func:
            router = import_custom_router(custom_decision_func)

        runnable = partial(
            runnable,
            routing_conditions=routing_conditions,
            debug=self.debug,
            custom_decision_func=router,
        )

        graph.add_conditional_edges(node, runnable, routing_nodes)

        return graph

    def _add_conditional_edges_function(self, graph: StateGraph, node: str, edge: List[str]) -> StateGraph:
        runnable_mod = import_module("plugin_agent.nodes.custom_code")

        for routing_function in edge:
            runnable = getattr(runnable_mod, routing_function)
            graph.add_conditional_edges(node, runnable)

        return graph

    def _compile(
        self, graph: StateGraph, checkpointer: Union[None, Literal["postgres", "sqlite", "memory"]]
    ) -> CompiledGraph:
        # if not checkpointer:
        # checkpointer = self.config["compilationParameters"]["checkpointer"]

        # if GraphCheckpointer.validate(checkpointer):
            # checkpointer = GraphCheckpointer.get(checkpointer)()

        interrupt_before = self.config["compilationParameters"]["interrupt_before"]
        interrupt_after = self.config["compilationParameters"]["interrupt_after"]

        compiled_graph = graph.compile(
            # checkpointer=checkpointer,
            interrupt_before=interrupt_before,
            interrupt_after=interrupt_after,
        )

        return compiled_graph

    def validate_config_keys(self) -> None:
        required_keys = {
            "type": str,
            "stateSchema": str,
            "stateType": str,
            "nodes": list,
            "startingPoint": str,
            "routes": list,
            "compilationParameters": dict,
            "agents": list,
        }

        config_keys = self.config.keys()

        for key, dtype in required_keys.items():
            if key not in config_keys:
                raise KeyError(f"Missing key {key} in configuration file")

            if not isinstance(self.config[key], dtype):
                raise TypeError(
                    f"Expected {dtype} for key {key} in configuration file but got {type(self.config[key])}"
                )

    def build_and_compile(
        self, checkpointer: Union[None, Literal["postgres", "sqlite", "memory"]] = None
    ) -> CompiledGraph:
        self.validate_config_keys()
        self.graph = self._get_base_graph()
        self.graph = self._add_nodes(self.graph)
        self.graph = self._set_entry_point(self.graph)
        self.graph = self._add_edges(self.graph)

        # 2025/07/11 remove the checkpointer parameter from the _compile method
        # self.graph = self._compile(self.graph, checkpointer)
        self.graph = self._compile(self.graph)

        return self.graph
