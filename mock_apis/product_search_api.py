from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="产品搜索API", description="支持货号/SKU模糊查询的产品定位接口")

mock_products = [
    {"product_id": "P001", "sku": "SKU0001", "货号": "HH-2024-001", "product_name": "无线蓝牙耳机 Pro", "category": "电子数码"},
    {"product_id": "P002", "sku": "SKU0002", "货号": "HH-2024-002", "product_name": "智能手表 Ultra", "category": "电子数码"},
    {"product_id": "P003", "sku": "SKU0003", "货号": "HH-2024-003", "product_name": "便携式充电宝", "category": "电子数码"},
    {"product_id": "P004", "sku": "SKU0004", "货号": "HH-2024-004", "product_name": "机械键盘 RGB", "category": "电脑配件"},
    {"product_id": "P005", "sku": "SKU0005", "货号": "HH-2024-005", "product_name": "无线鼠标", "category": "电脑配件"},
    {"product_id": "P006", "sku": "SKU0006", "货号": "HH-2024-006", "product_name": "显示器支架", "category": "电脑配件"},
    {"product_id": "P007", "sku": "SKU0007", "货号": "HH-2024-007", "product_name": "USB-C扩展坞", "category": "电脑配件"},
    {"product_id": "P008", "sku": "SKU0008", "货号": "HH-2024-008", "product_name": "降噪耳机", "category": "电子数码"},
    {"product_id": "P009", "sku": "SKU0009", "货号": "HH-2024-009", "product_name": "智能台灯", "category": "智能家居"},
    {"product_id": "P010", "sku": "SKU0010", "货号": "HH-2024-010", "product_name": "空气净化器", "category": "智能家居"},
    {"product_id": "P011", "sku": "SKU0011", "货号": "HH-2025-001", "product_name": "蓝牙音箱", "category": "电子数码"},
    {"product_id": "P012", "sku": "SKU0012", "货号": "HH-2025-002", "product_name": "手机支架", "category": "手机配件"},
]

class Product(BaseModel):
    product_id: str
    sku: str
    货号: str
    product_name: str
    category: str

class SearchResponse(BaseModel):
    total: int
    products: List[Product]

@app.get("/api/products/search", response_model=SearchResponse, summary="产品模糊搜索")
async def search_products(
    keyword: str = Query(..., description="搜索关键词，支持货号/SKU/产品名称模糊匹配"),
    limit: int = Query(10, ge=1, le=50, description="返回数量限制")
):
    keyword_lower = keyword.lower()
    matched = []
    
    for product in mock_products:
        if (keyword_lower in product["sku"].lower() or
            keyword_lower in product["货号"].lower() or
            keyword_lower in product["product_name"].lower()):
            matched.append(product)
            if len(matched) >= limit:
                break
    
    return {"total": len(matched), "products": matched}

@app.get("/api/products/{product_id}", response_model=Product, summary="根据产品ID查询详情")
async def get_product(product_id: str):
    for product in mock_products:
        if product["product_id"] == product_id:
            return product
    raise ValueError(f"产品ID {product_id} 不存在")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)