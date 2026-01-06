from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, AsyncGenerator
import aiosqlite
from langgraph.graph import StateGraph
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langchain_core.runnables.config import RunnableConfig
from helpers.config import get_settings, Settings
from langgraph.checkpoint.base import BaseCheckpointSaver



class BaseAgent(ABC):
    """
    A base class for LangGraph agents.
    Subclasses must implement a `build_graph()` method
    that returns a StateGraph.
    """

    def __init__(self):
        self._compiled_graph = None
        self.settings: Settings = get_settings()

    @abstractmethod
    def build_graph(self) -> StateGraph:
        """
        Construct and return a StateGraph with nodes and edges.
        """
        raise NotImplementedError


    async def get_checkpointer(self):
        conn = await aiosqlite.connect(self.settings.SQLITE_DB_PATH)
        checkpointer = AsyncSqliteSaver(conn)
        await checkpointer.setup()
        return checkpointer
    
    async def compile(self):
        """
        Compile the graph into an executable agent workflow.
        """
        graph = self.build_graph()
        self._compiled_graph = graph.compile(checkpointer=await self.get_checkpointer())
        return self._compiled_graph

    async def invoke(self, initial_state: Dict[str, Any], thread_id: Optional[str] = None):
        """
        Invoke the compiled agent with a starting state and optional config.
        """
        if self._compiled_graph is None:
            self._compiled_graph = await self.compile()
            
        runnable_config = RunnableConfig({ 'configurable': {  "thread_id": thread_id } } )
        return self._compiled_graph.invoke(initial_state, runnable_config)
    
    async def ainvoke(self, initial_state: Dict[str, Any], thread_id: Optional[str] = None):
        if self._compiled_graph is None:
            self._compiled_graph = await self.compile()
            
        runnable_config = RunnableConfig({ 'configurable': {  "thread_id": thread_id } } )
        return await self._compiled_graph.ainvoke(initial_state, runnable_config)
    
    
    async def stream(
        self,
        *args: Any,
        **kwargs: Any
    ) -> AsyncGenerator[Any, None]:
        """Default optional implementation (does nothing)."""
        yield {}
    
    def get_compiled_graph(self):
        return self._compiled_graph
