from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI(title="SAP Mock API", description="模拟SAP系统接口，提供库存查询、生产周期和MOQ信息")

mock_inventory = {
    "P001": {"warehouse": "WH01", "quantity": 1500, "location": "A-1-001", "unit": "个"},
    "P002": {"warehouse": "WH01", "quantity": 800, "location": "A-2-003", "unit": "个"},
    "P003": {"warehouse": "WH02", "quantity": 2500, "location": "B-1-005", "unit": "个"},
    "P004": {"warehouse": "WH01", "quantity": 320, "location": "A-3-002", "unit": "个"},
    "P005": {"warehouse": "WH03", "quantity": 5000, "location": "C-1-001", "unit": "个"},
    "P006": {"warehouse": "WH02", "quantity": 1200, "location": "B-2-007", "unit": "个"},
    "P007": {"warehouse": "WH01", "quantity": 680, "location": "A-1-008", "unit": "个"},
    "P008": {"warehouse": "WH03", "quantity": 950, "location": "C-2-004", "unit": "个"},
    "P009": {"warehouse": "WH01", "quantity": 2100, "location": "A-4-002", "unit": "个"},
    "P010": {"warehouse": "WH02", "quantity": 450, "location": "B-3-001", "unit": "个"},
    "P011": {"warehouse": "WH03", "quantity": 1800, "location": "C-1-009", "unit": "个"},
    "P012": {"warehouse": "WH01", "quantity": 3600, "location": "A-2-006", "unit": "个"},
}

mock_production_info = {
    "P001": {"production_cycle_days": 15, "moq": 100, "lead_time_days": 20, "production_line": "L001"},
    "P002": {"production_cycle_days": 25, "moq": 50, "lead_time_days": 30, "production_line": "L002"},
    "P003": {"production_cycle_days": 7, "moq": 500, "lead_time_days": 10, "production_line": "L003"},
    "P004": {"production_cycle_days": 20, "moq": 200, "lead_time_days": 25, "production_line": "L001"},
    "P005": {"production_cycle_days": 5, "moq": 1000, "lead_time_days": 7, "production_line": "L004"},
    "P006": {"production_cycle_days": 12, "moq": 150, "lead_time_days": 15, "production_line": "L003"},
    "P007": {"production_cycle_days": 18, "moq": 80, "lead_time_days": 22, "production_line": "L002"},
    "P008": {"production_cycle_days": 22, "moq": 60, "lead_time_days": 28, "production_line": "L001"},
    "P009": {"production_cycle_days": 10, "moq": 300, "lead_time_days": 14, "production_line": "L004"},
    "P010": {"production_cycle_days": 30, "moq": 30, "lead_time_days": 35, "production_line": "L002"},
    "P011": {"production_cycle_days": 14, "moq": 120, "lead_time_days": 18, "production_line": "L001"},
    "P012": {"production_cycle_days": 6, "moq": 600, "lead_time_days": 8, "production_line": "L004"},
}

class InventoryResponse(BaseModel):
    product_id: str
    warehouse: str
    quantity: int
    location: str
    unit: str

class ProductionResponse(BaseModel):
    product_id: str
    production_cycle_days: int
    moq: int
    lead_time_days: int
    production_line: str

@app.get("/api/sap/inventory", response_model=List[InventoryResponse], summary="查询库存信息")
async def get_inventory(product_ids: str = Query(..., description="产品ID列表，用逗号分隔")):
    ids = [p.strip() for p in product_ids.split(",")]
    results = []
    for product_id in ids:
        if product_id in mock_inventory:
            data = mock_inventory[product_id].copy()
            data["product_id"] = product_id
            results.append(data)
    return results

@app.get("/api/sap/production", response_model=List[ProductionResponse], summary="查询生产周期和MOQ")
async def get_production_info(product_ids: str = Query(..., description="产品ID列表，用逗号分隔")):
    ids = [p.strip() for p in product_ids.split(",")]
    results = []
    for product_id in ids:
        if product_id in mock_production_info:
            data = mock_production_info[product_id].copy()
            data["product_id"] = product_id
            results.append(data)
    return results

@app.get("/api/sap/product_info", summary="查询产品完整信息（库存+生产）")
async def get_product_full_info(product_id: str = Query(..., description="产品ID")):
    inventory = mock_inventory.get(product_id)
    production = mock_production_info.get(product_id)
    
    if not inventory or not production:
        return {"error": f"产品ID {product_id} 不存在"}
    
    return {
        "product_id": product_id,
        "inventory": inventory,
        "production": production
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)