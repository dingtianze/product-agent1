import os
import subprocess
import time
import threading
from dotenv import load_dotenv
from agent.graph import build_graph

load_dotenv()

def start_mock_api(api_name: str, port: int, script_path: str):
    print(f"启动 {api_name} (端口: {port})...")
    process = subprocess.Popen(
        ["python", script_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return process

def run_interactive_chat():
    print("\n=== 产品智能查询助手 ===")
    print("支持功能：产品搜索、库存查询、生产信息查询")
    print("输入 'exit' 退出\n")
    
    graph = build_graph()
    
    while True:
        user_input = input("请输入您的查询：")
        
        if user_input.lower() == "exit":
            print("谢谢使用，再见！")
            break
        
        if not user_input.strip():
            print("请输入有效的查询内容")
            continue
        
        print("\n处理中...")
        
        try:
            result = graph.invoke({
                "user_query": user_input,
                "messages": []
            })
            
            answer = result.get("final_answer", "抱歉，无法处理您的查询。")
            print(f"\n回答：\n{answer}\n")
            
        except Exception as e:
            print(f"\n处理失败：{str(e)}\n")

def main():
    print("=== 产品智能查询系统启动 ===")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    product_api_process = start_mock_api(
        "产品搜索API", 
        8001, 
        os.path.join(current_dir, "mock_apis", "product_search_api.py")
    )
    
    sap_api_process = start_mock_api(
        "SAP Mock API", 
        8002, 
        os.path.join(current_dir, "mock_apis", "sap_api.py")
    )
    
    time.sleep(3)
    
    try:
        run_interactive_chat()
    finally:
        print("\n关闭服务...")
        product_api_process.terminate()
        sap_api_process.terminate()
        product_api_process.wait()
        sap_api_process.wait()
        print("服务已关闭")

if __name__ == "__main__":
    main()