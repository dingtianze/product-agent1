import sys
import os
import subprocess
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def start_mock_apis():
    print("启动Mock API服务...")
    
    product_api = subprocess.Popen(
        [sys.executable, os.path.join(os.path.dirname(__file__), "mock_apis", "product_search_api.py")],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    sap_api = subprocess.Popen(
        [sys.executable, os.path.join(os.path.dirname(__file__), "mock_apis", "sap_api.py")],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)
    return product_api, sap_api

def run_tests():
    from agent.graph import build_graph
    
    graph = build_graph()
    tests_passed = 0
    total_tests = 3
    
    print("\n" + "="*60)
    print("测试1: 产品搜索 - 输入货号 HH-2024-001")
    print("="*60)
    result = graph.invoke({'user_query': '货号 HH-2024-001', 'messages': []})
    assert result.get('intent') == 'PRODUCT_SEARCH', f"意图分类失败: {result.get('intent')}"
    assert len(result.get('products_found', [])) == 1, f"产品搜索失败: {len(result.get('products_found', []))}"
    assert '无线蓝牙耳机 Pro' in result.get('final_answer', ''), f"回答不包含产品名称"
    print("✓ 测试1通过：产品搜索功能正常")
    tests_passed += 1
    
    print("\n" + "="*60)
    print("测试2: 库存查询 - 输入 SKU0002 的库存")
    print("="*60)
    result = graph.invoke({'user_query': '查询 SKU0002 的库存', 'messages': []})
    assert result.get('intent') == 'INVENTORY_QUERY', f"意图分类失败: {result.get('intent')}"
    assert '智能手表 Ultra' in result.get('final_answer', ''), f"回答不包含产品名称"
    assert '800个' in result.get('final_answer', ''), f"回答不包含库存数量"
    print("✓ 测试2通过：库存查询功能正常")
    tests_passed += 1
    
    print("\n" + "="*60)
    print("测试3: 生产信息查询 - 输入 SKU0003 的生产周期和MOQ")
    print("="*60)
    result = graph.invoke({'user_query': 'SKU0003 的生产周期和MOQ是多少', 'messages': []})
    assert result.get('intent') == 'PRODUCTION_QUERY', f"意图分类失败: {result.get('intent')}"
    assert '便携式充电宝' in result.get('final_answer', ''), f"回答不包含产品名称"
    assert '7天' in result.get('final_answer', ''), f"回答不包含生产周期"
    assert '500个' in result.get('final_answer', ''), f"回答不包含MOQ"
    print("✓ 测试3通过：生产信息查询功能正常")
    tests_passed += 1
    
    print("\n" + "="*60)
    print(f"测试结果: {tests_passed}/{total_tests} 通过")
    print("="*60)
    
    if tests_passed == total_tests:
        return True
    return False

if __name__ == "__main__":
    product_api, sap_api = None, None
    
    try:
        product_api, sap_api = start_mock_apis()
        success = run_tests()
        
        if success:
            print("\n🎉 所有测试通过！项目可以正常运行。")
            sys.exit(0)
        else:
            print("\n❌ 测试失败！")
            sys.exit(1)
            
    finally:
        if product_api:
            product_api.terminate()
            product_api.wait()
        if sap_api:
            sap_api.terminate()
            sap_api.wait()