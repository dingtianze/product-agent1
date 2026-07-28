from typing import Annotated, List, Optional, Dict
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[List, add_messages]
    user_query: str
    intent: str
    products_found: List[Dict]
    selected_product_id: Optional[str]
    inventory_info: Optional[Dict]
    production_info: Optional[Dict]
    final_answer: Optional[str]