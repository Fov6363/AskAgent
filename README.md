# 🤖 问答Agent (Planner架构)

基于大语言模型的智能问答助手，采用**Planner架构**实现智能任务规划和分解执行。使用Streamlit构建友好的Web界面。

## 功能特性

### 🗺️ 核心架构
- **Planner架构**: 智能任务分解、规划和执行
- **复杂度分析**: 自动识别查询复杂度并制定计划
- **任务分解**: 将复杂查询拆解为可执行的子任务
- **依赖管理**: 支持任务间的依赖关系和顺序执行
- **计划调整**: 根据执行结果动态调整计划

### 🤖 基础功能
- 支持多种API提供商（DeepSeek、OpenAI）
- **智能工具系统**（Tools）- 支持函数调用扩展能力
- **智能记忆管理**（SmartMemory）- 自动压缩长对话
- **完整日志系统** - 详细记录LLM调用、工具使用、性能监控
- 完整的对话记忆功能
- 可配置的生成参数（温度、最大token等）
- 友好的Web界面
- 支持清空对话历史
- 对话和记忆统计
- 默认使用DeepSeek API（性价比更高）

### 🗺️ 新增特性
- **实时计划跟踪**: 在界面中实时查看任务执行状态
- **计划详情展示**: 可视化任务列表、状态和耗时
- **错误处理**: 智能错误恢复和任务重试
- **性能优化**: 通过任务分解提高响应效率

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
│   ├── core.py         # Agent核心逻辑 (Planner架构)
│   ├── planner.py      # 智能规划器
│   ├── executor.py     # 任务执行器
│   ├── task.py         # 任务表示和管理
│   ├── memory.py       # 对话记忆
│   └── prompts.py      # Prompt模板
├── tools/
│   ├── base.py         # Tool基础类
│   ├── datetime_tool.py# 日期时间工具
│   └── manager.py      # 工具管理器
├── utils/
│   ├── api_client.py   # LLM API调用
│   └── logger.py       # 日志记录系统
├── config.py           # 配置文件
└── requirements.txt    # 依赖列表
```

## 使用说明

### 基础使用
1. 在侧边栏选择API提供商（DeepSeek或OpenAI）
2. 输入对应的API密钥
3. 选择模型和调整参数（可选）
4. 在主界面输入问题开始对话

### Planner特性
5. **查看计划状态**: 在侧边栏查看当前任务数量、完成率
6. **启用计划详情**: 勾选"🔍 显示计划详情"查看任务列表
7. **监控执行进度**: 实时查看任务状态和耗时信息
8. **清空计划**: 使用"🗑️ 清空计划"按钮重置计划状态
9. **清空对话**: 使用"🗑️ 清空对话"按钮重置整个会话

### 复杂查询示例
- "请告诉我现在的时间，然后帮我计算一下15+25*2等于多少"
- "帮我分析一下今天的天气情况，并根据天气给出穿搭建议"
- "研究人工智能在医疗领域的应用并且分析未来发展趋势"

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

## 🗺️ Planner架构详解

Planner架构将Agent从简单的问答工具升级为能够处理复杂任务的智能助手。

### 工作流程

1. **查询分析**: 自动识别查询的复杂度级别
   - `simple`: 单一任务，直接执行
   - `medium`: 2-3个子任务，顺序执行
   - `complex`: 多任务且有依赖关系

2. **任务分解**: 使用LLM将复杂查询分解为具体的子任务

3. **计划创建**: 生成包含任务、依赖、工具的执行计划

4. **按序执行**: 按照依赖关系和优先级执行任务

5. **结果综合**: 整合所有任务结果，生成最终回答

### 支持的任务类型

- **TOOL_CALL**: 需要工具调用的任务（时间查询、计算等）
- **ANALYSIS**: 分析类任务（比较、评估、总结）
- **MULTI_STEP**: 多步骤任务（流程制定、计划安排）
- **RESEARCH**: 研究类任务（信息收集、深度调研）
- **SYNTHESIS**: 综合类任务（信息整合、结论归纳）

## 测试和示例

### 测试Planner架构
```bash
# 运行完整的Planner架构测试
python test_planner.py
```

### 测试SmartMemory
```bash
# 运行测试脚本查看压缩效果
python test_smart_memory.py
```

## 🛠️ 智能工具系统

本项目集成了强大的工具调用功能，让Agent具备了执行具体任务的能力。

### 已实现的工具

#### 📅 日期时间工具 (get_datetime)
- **功能**：获取当前准确的日期和时间
- **触发**：当用户询问"今天是哪一天"、"现在几点"等时间相关问题
- **格式支持**：中文、英文、ISO格式等多种时间格式

#### 🧮 计算器工具 (calculate)  
- **功能**：执行数学计算，支持基本运算和数学函数
- **触发**：当用户提出计算问题如"1+1等于多少"、"计算2的3次方"
- **支持运算**：加减乘除、乘方、三角函数、开方等

### 工作原理

1. **智能识别**：LLM自动判断何时需要使用工具
2. **函数调用**：通过OpenAI Function Calling标准执行工具
3. **结果整合**：将工具返回的准确结果融入回答中
4. **无感体验**：用户无需学习命令，自然对话即可

### 扩展性设计

```python
# 添加新工具只需继承BaseTool
class MyTool(BaseTool):
    @property
    def name(self) -> str:
        return "my_tool"
    
    def execute(self, **kwargs):
        # 实现具体功能
        pass
```

### 测试工具功能

```bash
# 运行工具测试脚本
python test_tools.py
```

### 使用示例

- **时间查询**：用户："今天是几号？" → Agent调用日期工具 → "今天是2025年9月10日 星期三"
- **数学计算**：用户："15+25*2等于多少？" → Agent调用计算器 → "15+25*2 = 65"

## 📊 智能日志系统

本项目内置了完整的日志记录系统，帮助你详细了解Agent的每次运行过程。

### 日志记录内容

#### 🤖 LLM调用日志
- **请求详情**：输入消息、模型参数、可用工具
- **响应分析**：输出内容、工具调用、Token使用统计
- **性能监控**：调用耗时、成功失败状态

#### 🔧 工具调用日志  
- **执行过程**：工具名称、输入参数、执行状态
- **结果记录**：返回数据、错误信息、执行耗时
- **调试信息**：参数验证、异常处理详情

#### 👤 用户交互日志
- **完整会话**：用户输入、Agent回答、使用工具
- **会话统计**：响应时间、工具使用情况
- **体验分析**：交互质量、性能表现

### 日志配置

```python
# config.py中的日志配置
LOG_LEVEL = logging.INFO        # 日志级别
LOG_TO_FILE = True             # 文件记录
LOG_TO_CONSOLE = True          # 控制台输出
LOG_FILE_MAX_SIZE = 10 * 1024 * 1024  # 文件大小限制
```

### 日志文件位置

```
logs/
├── agent_20250910_164624.log  # 带时间戳的日志文件
└── latest.log                 # 最新日志文件符号链接
```

### 实时查看日志

```bash
# 实时跟踪最新日志
tail -f logs/latest.log

# 查看特定类型的日志
grep "🤖 LLM调用" logs/latest.log      # LLM调用日志
grep "🔧 工具调用" logs/latest.log      # 工具调用日志
grep "👤 用户交互" logs/latest.log      # 用户交互日志
```

### 测试日志功能
```bash
# 运行日志系统测试
python test_logging.py
```

### 测试工具功能
```bash
# 运行工具测试脚本
python test_tools.py
```

## 📚 详细文档

- **[PLANNER_EXAMPLES.md](PLANNER_EXAMPLES.md)**: Planner架构使用示例和最佳实践
- **[design.md](design.md)**: 项目技术设计文档
- 日志文件: `logs/` 目录下的详细执行日志

### 日志分析示例

实际的日志输出示例：
```
2025-09-10 16:46:24 - QAAgent - INFO - 🗣️ 收到用户问题: 今天是哪一天？
2025-09-10 16:46:24 - LLMClient - INFO - 🤖 LLM调用开始
2025-09-10 16:46:24 - LLMClient - INFO - 模型: deepseek-chat
2025-09-10 16:46:24 - QAAgent - INFO - 🔧 开始处理 1 个工具调用
2025-09-10 16:46:24 - QAAgent - INFO - 🛠️ 执行工具 1/1: get_datetime
2025-09-10 16:46:24 - QAAgent - INFO - 📊 执行状态: ✅ 成功
2025-09-10 16:46:24 - QAAgent - INFO - 👤 用户交互会话 - 总耗时: 1.25秒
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