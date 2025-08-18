import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg import Connection
from langgraph.graph import START, MessagesState, StateGraph
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from companion import CompanionPersonalities, CompanionType
from typing import Dict, Optional

# Set OpenAI API key if not already set
if not os.environ.get("OPENAI_API_KEY"):
    os.environ[
        "OPENAI_API_KEY"] = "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"



# Initialize the model
model = ChatOpenAI(model="gpt-4o-mini")

class CompanionGraphManager:
    """Manages companion-level graphs with persistent thread storage"""
    
    def __init__(self, checkpointer: PostgresSaver):
        self.checkpointer = checkpointer
        self.companion_graphs: Dict[CompanionType, StateGraph] = {}
        self._initialize_companion_graphs()
    
    def _initialize_companion_graphs(self):
        """Initialize graphs for each companion type"""
        for companion_type in CompanionType:
            self.companion_graphs[companion_type] = self._create_companion_graph(companion_type)
    
    def _create_companion_graph(self, companion_type: CompanionType) -> StateGraph:
        """Create a graph for a specific companion type"""
        workflow = StateGraph(state_schema=MessagesState)
        
        # Get companion-specific prompt template
        prompt_template = CompanionPersonalities.get_system_prompt(companion_type)
        
        def call_model(state: MessagesState):
            prompt = prompt_template.invoke(state)
            response = model.invoke(prompt)
            return {"messages": response}
        
        # Add nodes and edges
        workflow.add_node("model", call_model)
        workflow.add_edge(START, "model")
        
        # Compile with checkpointer for persistence
        return workflow.compile(checkpointer=self.checkpointer)
    
    def get_companion_graph(self, companion_type: CompanionType) -> StateGraph:
        """Get the graph for a specific companion type"""
        return self.companion_graphs[companion_type]
    
    def _get_thread_id(self, user_id: str, companion_type: CompanionType) -> str:
        """Generate a unique thread_id for user + companion combination"""
        return f"{user_id}_{companion_type.value}"
    
    def chat_with_companion(self, user_id: str, message: str, companion_type: CompanionType) -> str:
        """Chat with a specific companion using unique thread_id per companion"""
        graph = self.get_companion_graph(companion_type)
        
        # Use unique thread_id for persistence (user_id + companion_type)
        thread_id = self._get_thread_id(user_id, companion_type)
        config = {"configurable": {"thread_id": thread_id}}
        
        # Create input message
        input_messages = [HumanMessage(message)]
        
        # Invoke the graph
        output = graph.invoke({"messages": input_messages}, config)
        
        # Get the last response
        response = output["messages"][-1]
        return response.content
    
    def get_conversation_history(self, user_id: str, companion_type: CompanionType) -> list:
        """Get conversation history for a user with a specific companion"""
        graph = self.get_companion_graph(companion_type)
        thread_id = self._get_thread_id(user_id, companion_type)
        config = {"configurable": {"thread_id": thread_id}}
        
        curr_state = graph.get_state(config)
        if curr_state and hasattr(curr_state, 'values') and 'messages' in curr_state.values:
            return curr_state.values['messages']
        return []
    
    def get_all_companion_histories(self, user_id: str) -> Dict[CompanionType, list]:
        """Get conversation history for a user across all companions"""
        histories = {}
        for companion_type in CompanionType:
            histories[companion_type] = self.get_conversation_history(user_id, companion_type)
        return histories





if __name__ == "__main__":
    print("This module is designed to be imported, not run directly.")
    print("Use main.py to run the FastAPI server.")