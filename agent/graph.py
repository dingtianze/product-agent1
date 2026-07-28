from langgraph.graph import StateGraph, START, END
from agent.state import AgentState
from agent.nodes import (
    classify_intent,
    search_product_node,
    query_inventory_node,
    query_production_node,
    synthesize_answer
)

def build_graph():
    graph = StateGraph(AgentState)
    
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("search_product", search_product_node)
    graph.add_node("query_inventory", query_inventory_node)
    graph.add_node("query_production", query_production_node)
    graph.add_node("synthesize_answer", synthesize_answer)
    
    graph.set_entry_point("classify_intent")
    
    def route_intent(state: AgentState) -> str:
        intent = state.get("intent", "")
        if intent == "PRODUCT_SEARCH":
            return "search_product"
        elif intent == "INVENTORY_QUERY":
            return "query_inventory"
        elif intent == "PRODUCTION_QUERY":
            return "query_production"
        else:
            return "synthesize_answer"
    
    graph.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            "search_product": "search_product",
            "query_inventory": "query_inventory",
            "query_production": "query_production",
            "synthesize_answer": "synthesize_answer"
        }
    )
    
    graph.add_edge("search_product", "synthesize_answer")
    graph.add_edge("query_inventory", "synthesize_answer")
    graph.add_edge("query_production", "synthesize_answer")
    graph.add_edge("synthesize_answer", END)
    
    app = graph.compile()
    return app