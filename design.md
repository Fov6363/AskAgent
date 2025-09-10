# 轻量级问答Agent设计文档

## 整体架构
```
用户输入 → Streamlit界面 → Agent处理器 → LLM API → 回答显示
```

## 核心组件设计

### 1. 项目结构
```
ask_agent/
├── app.py              # Streamlit主应用
├── agent/
│   ├── __init__.py
│   ├── core.py         # Agent核心逻辑
│   ├── prompts.py      # Prompt模板
│   └── memory.py       # 对话记忆
├── utils/
│   ├── __init__.py
│   └── api_client.py   # LLM API调用
├── config.py           # 配置文件
└── requirements.txt
```

### 2. 核心模块功能

**Agent核心类**:
```python
class QAAgent:
    def __init__(self, model_name, api_key):
        self.llm_client = LLMClient(model_name, api_key)
        self.memory = ConversationMemory()
        
    def ask(self, question: str) -> str:
        # 1. 构建上下文
        # 2. 调用LLM
        # 3. 保存对话
        # 4. 返回答案
```

**记忆模块**:
- 简单列表存储对话历史
- 支持清空会话
- 可选择性保留重要上下文

## 技术实现方案

### 技术选型
- **前端**: Streamlit (快速原型)
- **后端**: Python 3.8+
- **LLM**: OpenAI GPT-3.5/4 或 Claude API
- **依赖管理**: pip + requirements.txt

### 关键实现点

1. **Streamlit界面**:
   - 聊天界面组件 (`st.chat_message`)
   - 输入框 (`st.chat_input`)
   - 侧边栏配置 (API key, 模型选择)

2. **Prompt工程**:
   ```python
   SYSTEM_PROMPT = """
   你是一个专业的问答助手，请：
   1. 准确回答用户问题
   2. 承认不知道的事情
   3. 保持友好专业的语调
   """
   ```

3. **错误处理**:
   - API调用失败重试
   - 网络异常处理
   - 用户输入验证

### 开发步骤
1. 搭建基础Streamlit应用
2. 实现LLM API调用
3. 添加对话记忆功能
4. 优化界面和体验
5. 添加配置和错误处理

### 预估开发时间
- 基础版本: 2-3天
- 完善版本: 1周