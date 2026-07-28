import os
import re
from typing import Dict, List, Any
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(env_path)

USE_MOCK_LLM = os.getenv("USE_MOCK_LLM", "false").lower() == "true"

class MockIntentClassifier:
    def invoke(self, inputs: Dict[str, str]) -> str:
        user_query = inputs.get("user_query", "").lower()
        
        inventory_keywords = ["库存", "库存数量", "库存位置", "库存信息", "多少货", "还有多少", "available", "stock"]
        production_keywords = ["生产周期", "moq", "最小起订量", "交期", "lead time", "production", "生产"]
        product_keywords = ["货号", "sku", "产品", "物料", "编号", "型号", "code", "id"]
        
        if any(kw in user_query for kw in inventory_keywords):
            return "INVENTORY_QUERY"
        elif any(kw in user_query for kw in production_keywords):
            return "PRODUCTION_QUERY"
        elif any(kw in user_query for kw in product_keywords):
            return "PRODUCT_SEARCH"
        else:
            return "OTHER"

if USE_MOCK_LLM:
    intent_classifier = MockIntentClassifier()
else:
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    
    llm = ChatOpenAI(
        model="gpt-3.5-turbo", 
        temperature=0, 
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL")
    )
    
    intent_classify_prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个严格的意图分类器。请根据用户问题选择以下意图之一：\n\n"
                   "意图定义：\n"
                   "- PRODUCT_SEARCH: 输入货号/SKU/产品编号等，用于定位产品\n"
                   "- INVENTORY_QUERY: 查询库存数量、库存位置、可用库存等\n"
                   "- PRODUCTION_QUERY: 查询生产周期、MOQ、交期等\n"
                   "- OTHER: 其他问题，如问候、闲聊、无关问题\n\n"
                   "关键判断：\n"
                   "1. 如果问题包含'库存'这个词 → INVENTORY_QUERY\n"
                   "2. 如果问题包含'生产'或'MOQ'或'交期' → PRODUCTION_QUERY\n"
                   "3. 如果包含货号/SKU/产品编号等标识符 → PRODUCT_SEARCH\n"
                   "4. 如果只是问候语（你好、hello等）或无关问题 → OTHER\n\n"
                   "示例：\n"
                   "- 输入: 货号 HH-2024-001 → PRODUCT_SEARCH\n"
                   "- 输入: 查询 SKU0002 的库存 → INVENTORY_QUERY\n"
                   "- 输入: SKU0003 的生产周期和MOQ是多少 → PRODUCTION_QUERY\n"
                   "- 输入: 你好 → OTHER\n"
                   "- 输入: hello → OTHER\n"
                   "- 输入: 今天天气怎么样 → OTHER\n\n"
                   "请只输出一个词：PRODUCT_SEARCH 或 INVENTORY_QUERY 或 PRODUCTION_QUERY 或 OTHER。"),
        ("human", "{user_query}")
    ])
    
    intent_classifier = intent_classify_prompt | llm | StrOutputParser()

def extract_keyword(user_query: str) -> str:
    sku_pattern = re.compile(r'(SKU|sku|SKU码|sku码)[\s:-]*([A-Za-z0-9]+)', re.IGNORECASE)
    product_code_pattern = re.compile(r'(货号|产品编号|产品ID|物料号|物料编码)[\s:-]*([A-Za-z0-9-]+)', re.IGNORECASE)
    general_code_pattern = re.compile(r'([A-Za-z0-9-]{4,})')
    
    sku_match = sku_pattern.search(user_query)
    if sku_match:
        return sku_match.group(2) if sku_match.group(2) else sku_match.group(1)
    
    product_match = product_code_pattern.search(user_query)
    if product_match:
        return product_match.group(2) if product_match.group(2) else product_match.group(1)
    
    general_match = general_code_pattern.search(user_query)
    if general_match:
        return general_match.group(1)
    
    return user_query

def classify_intent(state: Dict[str, Any]) -> Dict[str, Any]:
    user_query = state["user_query"]
    intent = intent_classifier.invoke({"user_query": user_query}).strip()
    print(f"意图分类结果: {intent}")
    return {"intent": intent}

def search_product_node(state: Dict[str, Any]) -> Dict[str, Any]:
    from agent.tools import search_products
    
    user_query = state["user_query"]
    keyword = extract_keyword(user_query)
    print(f"提取关键词: {keyword}")
    
    products = search_products(keyword)
    print(f"搜索到 {len(products)} 个产品")
    
    return {"products_found": products}

def query_inventory_node(state: Dict[str, Any]) -> Dict[str, Any]:
    from agent.tools import get_inventory
    
    products_found = state.get("products_found", [])
    
    if not products_found:
        user_query = state["user_query"]
        keyword = extract_keyword(user_query)
        from agent.tools import search_products
        products_found = search_products(keyword)
        if not products_found:
            return {"inventory_info": {"error": "未找到匹配的产品"}}
    
    product_ids = [p["product_id"] for p in products_found]
    inventory = get_inventory(product_ids)
    
    result = {"products": products_found, "inventory": inventory}
    return {"inventory_info": result}

def query_production_node(state: Dict[str, Any]) -> Dict[str, Any]:
    from agent.tools import get_production_info
    
    products_found = state.get("products_found", [])
    
    if not products_found:
        user_query = state["user_query"]
        keyword = extract_keyword(user_query)
        from agent.tools import search_products
        products_found = search_products(keyword)
        if not products_found:
            return {"production_info": {"error": "未找到匹配的产品"}}
    
    product_ids = [p["product_id"] for p in products_found]
    production = get_production_info(product_ids)
    
    result = {"products": products_found, "production": production}
    return {"production_info": result}

def synthesize_answer(state: Dict[str, Any]) -> Dict[str, Any]:
    intent = state.get("intent", "")
    products_found = state.get("products_found", [])
    inventory_info = state.get("inventory_info")
    production_info = state.get("production_info")
    
    if intent == "PRODUCT_SEARCH":
        if products_found:
            product_list = "\n".join([
                f"- {p['product_name']} (产品ID: {p['product_id']}, SKU: {p['sku']}, 货号: {p['货号']})" 
                for p in products_found
            ])
            answer = f"根据您的查询，找到以下产品：\n{product_list}\n\n您可以继续查询库存或生产信息。"
        else:
            answer = "未找到匹配的产品，请尝试其他关键词。"
    
    elif intent == "INVENTORY_QUERY":
        if inventory_info and "error" not in inventory_info:
            products = inventory_info.get("products", [])
            inventory = inventory_info.get("inventory", [])
            inventory_dict = {item["product_id"]: item for item in inventory}
            
            result_lines = []
            for product in products:
                inv = inventory_dict.get(product["product_id"])
                if inv:
                    result_lines.append(
                        f"- {product['product_name']} (产品ID: {product['product_id']})\n"
                        f"  仓库: {inv['warehouse']}, 数量: {inv['quantity']}{inv['unit']}, 库位: {inv['location']}"
                    )
                else:
                    result_lines.append(
                        f"- {product['product_name']} (产品ID: {product['product_id']})\n"
                        f"  暂无库存信息"
                    )
            
            result_text = "\n\n".join(result_lines)
            answer = f"库存查询结果：\n\n{result_text}"
        else:
            answer = "无法查询库存信息，请稍后重试。"
    
    elif intent == "PRODUCTION_QUERY":
        if production_info and "error" not in production_info:
            products = production_info.get("products", [])
            production = production_info.get("production", [])
            production_dict = {item["product_id"]: item for item in production}
            
            result_lines = []
            for product in products:
                prod = production_dict.get(product["product_id"])
                if prod:
                    result_lines.append(
                        f"- {product['product_name']} (产品ID: {product['product_id']})\n"
                        f"  生产周期: {prod['production_cycle_days']}天, MOQ: {prod['moq']}个, 交期: {prod['lead_time_days']}天, 产线: {prod['production_line']}"
                    )
                else:
                    result_lines.append(
                        f"- {product['product_name']} (产品ID: {product['product_id']})\n"
                        f"  暂无生产信息"
                    )
            
            result_text = "\n\n".join(result_lines)
            answer = f"生产信息查询结果：\n\n{result_text}"
        else:
            answer = "无法查询生产信息，请稍后重试。"
    
    else:
        answer = "不回复库存以外的内容"
    
    return {"final_answer": answer}