# 产品智能查询系统

基于 LangGraph 的企业级产品智能查询 Agent，支持产品搜索、库存查询和生产信息查询。

## 技术栈

- **LangGraph**: 智能体工作流编排框架
- **LangChain**: LLM 应用开发工具链
- **FastAPI**: Mock API 服务
- **OpenAI GPT-3.5**: 意图分类与自然语言处理

## 项目架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户交互层                                │
│                   main.py (交互式命令行)                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      LangGraph Agent                            │
│  ┌──────────────┐    ┌──────────────────────────────────────┐   │
│  │ classify     │───▶│              route_intent             │   │
│  │   intent     │    │  PRODUCT_SEARCH → search_product     │   │
│  └──────────────┘    │  INVENTORY_QUERY → query_inventory   │   │
│                      │  PRODUCTION_QUERY → query_production │   │
│                      └──────────────────────────────────────┘   │
│                              │                                  │
│         ┌────────────────────┼────────────────────┐            │
│         ▼                    ▼                    ▼            │
│  ┌─────────────┐    ┌───────────────┐    ┌────────────────┐    │
│  │search_      │    │query_        │    │query_          │    │
│  │ product     │    │ inventory     │    │ production     │    │
│  └─────────────┘    └───────────────┘    └────────────────┘    │
│         │                    │                    │            │
│         └────────────────────┼────────────────────┘            │
│                              ▼                                 │
│                    ┌─────────────────┐                         │
│                    │synthesize_answer│                         │
│                    └─────────────────┘                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Mock API 服务层                            │
│  ┌───────────────────────────────┐  ┌───────────────────────┐   │
│  │   产品搜索API (端口 8001)      │  │   SAP Mock API        │   │
│  │  /api/products/search         │  │  (端口 8002)          │   │
│  │  /api/products/{product_id}   │  │  /api/sap/inventory   │   │
│  │                               │  │  /api/sap/production  │   │
│  └───────────────────────────────┘  └───────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 功能特性

1. **产品搜索**: 支持货号、SKU、产品名称模糊查询
2. **库存查询**: 查询产品库存数量、仓库位置等信息
3. **生产信息查询**: 查询生产周期、MOQ（最小起订量）、交期等信息

## 快速开始

### 环境要求

- Python 3.10+
- OpenAI API Key

### 安装步骤

1. 克隆项目

```bash
git clone <repository-url>
cd agent_project
```

2. 安装依赖

```bash
pip install -r requirements.txt
```

3. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
OPENAI_API_KEY=your_openai_api_key_here
PRODUCT_API_URL=http://localhost:8001
SAP_API_URL=http://localhost:8002
USE_MOCK_LLM=true
```

**环境变量说明：**
- `OPENAI_API_KEY`: OpenAI API Key（可选，`USE_MOCK_LLM=true` 时无需填写）
- `PRODUCT_API_URL`: 产品搜索API地址
- `SAP_API_URL`: SAP Mock API地址
- `USE_MOCK_LLM`: 是否使用Mock意图分类器（`true`=无需API Key即可运行，`false`=使用GPT-3.5进行意图分类）

**注意：** 默认使用Mock模式，无需OpenAI API Key即可运行项目进行演示。如需使用真实LLM进行意图分类，将 `USE_MOCK_LLM` 设置为 `false` 并填写有效的 `OPENAI_API_KEY`。

### 运行项目

```bash
python main.py
```

系统会自动启动两个 Mock API 服务，然后进入交互式聊天界面。

## 使用示例

### 1. 产品搜索

```
请输入您的查询：货号 HH-2024-001

回答：
根据您的查询，找到以下产品：
- 无线蓝牙耳机 Pro (产品ID: P001, SKU: SKU0001, 货号: HH-2024-001)

您可以继续查询库存或生产信息。
```

### 2. 库存查询

```
请输入您的查询：查询 SKU0002 的库存

回答：
库存查询结果：

- 智能手表 Ultra (产品ID: P002)
  仓库: WH01, 数量: 800个, 库位: A-2-003
```

### 3. 生产信息查询

```
请输入您的查询：SKU0003 的生产周期和MOQ是多少

回答：
生产信息查询结果：

- 便携式充电宝 (产品ID: P003)
  生产周期: 7天, MOQ: 500个, 交期: 10天, 产线: L003
```

## API 接口说明

### 产品搜索 API (端口 8001)

- `GET /api/products/search?keyword={keyword}&limit={limit}` - 产品模糊搜索
- `GET /api/products/{product_id}` - 根据产品ID查询详情

### SAP Mock API (端口 8002)

- `GET /api/sap/inventory?product_ids={ids}` - 查询库存信息
- `GET /api/sap/production?product_ids={ids}` - 查询生产周期和MOQ
- `GET /api/sap/product_info?product_id={id}` - 查询产品完整信息

## 项目结构

```
agent_project/
├── agent/
│   ├── __init__.py
│   ├── state.py        # 智能体状态定义
│   ├── tools.py        # 工具函数（API调用）
│   ├── nodes.py        # 图节点逻辑
│   └── graph.py        # 图构建与路由
├── mock_apis/
│   ├── product_search_api.py    # 产品搜索API
│   └── sap_api.py               # SAP Mock API
├── .env.example        # 环境变量模板
├── .gitignore          # Git忽略文件
├── main.py             # 主入口
├── README.md           # 项目说明
└── requirements.txt    # 依赖清单
```

## 设计亮点

1. **意图分类**: 使用 LLM 进行意图识别，支持多轮对话
2. **条件路由**: 基于意图动态路由到不同处理节点
3. **工具调用**: 通过 HTTP 调用外部 API 获取真实数据
4. **模块化设计**: 清晰的节点职责划分，易于扩展
5. **Mock 数据**: 完整的模拟数据，方便本地开发和演示

## License

MIT