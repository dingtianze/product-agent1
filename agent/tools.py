import os
import requests
from dotenv import load_dotenv
from typing import List, Dict

env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(env_path)

PRODUCT_API_URL = os.getenv("PRODUCT_API_URL", "http://localhost:8001")
SAP_API_URL = os.getenv("SAP_API_URL", "http://localhost:8002")

def search_products(keyword: str) -> List[Dict]:
    try:
        response = requests.get(f"{PRODUCT_API_URL}/api/products/search", params={"keyword": keyword, "limit": 10})
        response.raise_for_status()
        data = response.json()
        return data.get("products", [])
    except Exception as e:
        print(f"搜索产品失败: {str(e)}")
        return []

def get_inventory(product_ids: List[str]) -> List[Dict]:
    try:
        ids_str = ",".join(product_ids)
        response = requests.get(f"{SAP_API_URL}/api/sap/inventory", params={"product_ids": ids_str})
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"查询库存失败: {str(e)}")
        return []

def get_production_info(product_ids: List[str]) -> List[Dict]:
    try:
        ids_str = ",".join(product_ids)
        response = requests.get(f"{SAP_API_URL}/api/sap/production", params={"product_ids": ids_str})
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"查询生产信息失败: {str(e)}")
        return []