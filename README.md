# 问答Agent

基于大语言模型的智能问答助手，使用Streamlit构建Web界面。

## 功能特性

- 🤖 支持多种API提供商（DeepSeek、OpenAI）
- 🧠 **智能记忆管理**（SmartMemory）- 自动压缩长对话
- 💬 完整的对话记忆功能
- ⚙️ 可配置的生成参数（温度、最大token等）
- 🎨 友好的Web界面
- 🔄 支持清空对话历史
- 📊 对话和记忆统计
- 🚀 默认使用DeepSeek API（性价比更高）

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置API密钥

创建 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的API密钥：

```
# DeepSeek API配置（推荐，性价比高）
DEEPSEEK_API_KEY=sk-your-deepseek-api-key-here

# OpenAI API配置（可选）
OPENAI_API_KEY=sk-your-openai-api-key-here
```

### 3. 运行应用

```bash
streamlit run app.py
```

应用将在浏览器中自动打开 `http://localhost:8501`

## 项目结构

```
ask_agent/
├── app.py              # Streamlit主应用
├── agent/
│   ├── core.py         # Agent核心逻辑
│   ├── memory.py       # 对话记忆
│   └── prompts.py      # Prompt模板
├── utils/
│   └── api_client.py   # LLM API调用
├── config.py           # 配置文件
└── requirements.txt    # 依赖列表
```

## 使用说明

1. 在侧边栏选择API提供商（DeepSeek或OpenAI）
2. 输入对应的API密钥
3. 选择模型和调整参数（可选）
4. 在主界面输入问题开始对话
5. 观察侧边栏的记忆压缩统计信息
6. 使用"清空对话"按钮重置对话历史

## 支持的模型

### DeepSeek（推荐）
- deepseek-chat - 通用对话模型
- deepseek-coder - 代码专用模型

### OpenAI
- gpt-3.5-turbo
- gpt-4
- gpt-4-turbo-preview

## 🧠 SmartMemory 智能记忆

本项目采用了**升级方案1**的智能压缩记忆系统，解决长对话中的上下文管理问题。

### 工作原理

1. **自动压缩**：当对话消息达到阈值（默认15条）时自动触发
2. **智能总结**：使用LLM总结旧对话的关键内容
3. **上下文保持**：保留最近对话 + 历史总结，确保连续性
4. **资源优化**：有效控制token使用量，降低API成本

### 配置参数

```python
# config.py中的Memory配置
MEMORY_MAX_MESSAGES = 20      # 最大消息数量
MEMORY_COMPRESS_THRESHOLD = 15 # 触发压缩的阈值  
MEMORY_COMPRESS_TO = 8        # 压缩后保留的消息数量
```

### 压缩效果

- ✅ **长对话支持**：支持无限长度对话而不丢失上下文
- ✅ **成本优化**：减少不必要的token消费
- ✅ **性能稳定**：避免上下文过长导致的响应变慢
- ✅ **智能保留**：重要信息通过总结得到保存

### 测试SmartMemory

```bash
# 运行测试脚本查看压缩效果
python test_smart_memory.py
```

## 为什么推荐DeepSeek？

- 💰 **价格优势**：比OpenAI便宜很多
- 🚀 **性能优秀**：在中文对话方面表现出色
- 🔧 **兼容性好**：完全兼容OpenAI API格式

## 注意事项

- 需要有效的API密钥（DeepSeek或OpenAI）
- 确保网络连接正常
- 建议在虚拟环境中运行
- DeepSeek API注册地址：https://platform.deepseek.com/