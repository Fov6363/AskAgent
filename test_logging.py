#!/usr/bin/env python3
"""
日志系统测试脚本

测试Agent的日志记录功能，包括LLM调用、工具使用等
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.logger import get_logger, AgentLogger
import logging
import json
import time

def test_basic_logging():
    """测试基础日志功能"""
    print("📝 基础日志功能测试")
    print("=" * 40)
    
    # 创建测试日志器
    logger = get_logger("TestLogger", level=logging.DEBUG)
    
    # 测试不同级别的日志
    logger.logger.debug("这是一条DEBUG日志")
    logger.logger.info("这是一条INFO日志") 
    logger.logger.warning("这是一条WARNING日志")
    logger.logger.error("这是一条ERROR日志")
    
    print("✅ 基础日志测试完成")
    print()

def test_llm_call_logging():
    """测试LLM调用日志"""
    print("🤖 LLM调用日志测试")
    print("=" * 40)
    
    logger = get_logger("LLMTest")
    
    # 模拟LLM调用数据
    mock_messages = [
        {"role": "system", "content": "你是一个智能助手"},
        {"role": "user", "content": "今天是哪一天？"},
    ]
    
    mock_response = {
        "content": "",
        "tool_calls": [
            {
                "id": "call_123", 
                "name": "get_datetime",
                "arguments": '{"format": "chinese"}'
            }
        ],
        "usage_info": {
            "prompt_tokens": 45,
            "completion_tokens": 20,
            "total_tokens": 65
        }
    }
    
    mock_tools = [
        {
            "type": "function",
            "function": {
                "name": "get_datetime",
                "description": "获取当前日期时间"
            }
        }
    ]
    
    # 记录模拟的LLM调用
    logger.log_llm_call(
        messages=mock_messages,
        response=mock_response,
        tools=mock_tools,
        model="deepseek-chat",
        duration=1.25
    )
    
    print("✅ LLM调用日志测试完成")
    print()

def test_tool_call_logging():
    """测试工具调用日志"""
    print("🔧 工具调用日志测试")
    print("=" * 40)
    
    logger = get_logger("ToolTest")
    
    # 模拟成功的工具调用
    success_result = {
        "success": True,
        "data": "2025年9月10日 星期三 16:30:00",
        "message": "现在是 2025年9月10日 星期三 16:30:00"
    }
    
    logger.log_tool_call(
        tool_name="get_datetime",
        arguments={"format": "chinese"},
        result=success_result,
        duration=0.15
    )
    
    # 模拟失败的工具调用
    failure_result = {
        "success": False,
        "data": None,
        "message": "参数解析失败"
    }
    
    logger.log_tool_call(
        tool_name="calculate",
        arguments={"expression": "invalid_expr"},
        result=failure_result,
        duration=0.03
    )
    
    print("✅ 工具调用日志测试完成")
    print()

def test_user_interaction_logging():
    """测试用户交互日志"""
    print("👤 用户交互日志测试")
    print("=" * 40)
    
    logger = get_logger("InteractionTest")
    
    # 模拟用户交互
    logger.log_user_interaction(
        user_input="今天是哪一天？",
        agent_response="根据最新信息，今天是2025年9月10日 星期三",
        tools_used=["get_datetime"],
        duration=2.34
    )
    
    # 模拟无工具使用的交互
    logger.log_user_interaction(
        user_input="你好，介绍一下自己",
        agent_response="你好！我是一个基于大语言模型的智能问答助手...",
        tools_used=[],
        duration=0.87
    )
    
    print("✅ 用户交互日志测试完成")
    print()

def test_memory_compression_logging():
    """测试记忆压缩日志"""
    print("🧠 记忆压缩日志测试")
    print("=" * 40)
    
    logger = get_logger("MemoryTest")
    
    # 模拟记忆压缩事件
    logger.log_memory_compression(
        old_count=15,
        new_count=8, 
        compression_id=1
    )
    
    logger.log_memory_compression(
        old_count=20,
        new_count=10,
        compression_id=2
    )
    
    print("✅ 记忆压缩日志测试完成")
    print()

def test_log_file_creation():
    """测试日志文件创建"""
    print("📁 日志文件创建测试")
    print("=" * 40)
    
    # 检查logs目录
    if os.path.exists("logs"):
        log_files = os.listdir("logs")
        print(f"日志目录存在，包含 {len(log_files)} 个文件:")
        for file in log_files:
            file_path = os.path.join("logs", file)
            file_size = os.path.getsize(file_path)
            print(f"  - {file} ({file_size} bytes)")
        
        # 检查最新日志文件
        latest_log = os.path.join("logs", "latest.log")
        if os.path.exists(latest_log):
            print(f"\n📄 最新日志文件内容预览:")
            try:
                with open(latest_log, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    preview_lines = lines[-10:] if len(lines) > 10 else lines
                    for i, line in enumerate(preview_lines, 1):
                        print(f"  [{i}] {line.rstrip()}")
            except Exception as e:
                print(f"  读取日志文件失败: {e}")
    else:
        print("日志目录尚未创建")
    
    print("✅ 日志文件测试完成")
    print()

def simulate_agent_session():
    """模拟完整的Agent会话日志"""
    print("🎭 模拟Agent会话")
    print("=" * 40)
    
    logger = get_logger("AgentSession")
    
    # 模拟Agent初始化
    logger.logger.info("QAAgent初始化完成 - 模型: deepseek-chat, 工具数量: 2")
    
    # 模拟用户问题1：时间查询
    logger.logger.info("🗣️ 收到用户问题: 今天是哪一天？")
    
    # 模拟LLM调用（带工具）
    time.sleep(0.1)  # 模拟延迟
    logger.logger.info("🔧 开始处理 1 个工具调用")
    logger.logger.info("🛠️ 执行工具 1/1: get_datetime")
    
    # 模拟工具执行
    logger.log_tool_call(
        tool_name="get_datetime",
        arguments={"format": "chinese"},
        result={"success": True, "data": "2025年9月10日 星期三", "message": "现在是 2025年9月10日 星期三"},
        duration=0.05
    )
    
    logger.logger.info("🔄 让LLM基于工具结果生成最终回答")
    logger.logger.info("✅ 工具调用流程完成，生成最终回答")
    
    # 记录完整交互
    logger.log_user_interaction(
        user_input="今天是哪一天？",
        agent_response="根据最新信息，今天是2025年9月10日 星期三",
        tools_used=["get_datetime"],
        duration=1.5
    )
    
    # 模拟用户问题2：计算
    logger.logger.info("🗣️ 收到用户问题: 计算15+25*2等于多少？")
    
    logger.logger.info("🔧 开始处理 1 个工具调用")
    logger.logger.info("🛠️ 执行工具 1/1: calculate")
    
    logger.log_tool_call(
        tool_name="calculate",
        arguments={"expression": "15+25*2"},
        result={"success": True, "data": 65, "message": "15+25*2 = 65"},
        duration=0.02
    )
    
    logger.log_user_interaction(
        user_input="计算15+25*2等于多少？",
        agent_response="15+25*2 = 65",
        tools_used=["calculate"],
        duration=0.8
    )
    
    print("✅ Agent会话模拟完成")
    print()

if __name__ == "__main__":
    print("🧪 Agent日志系统测试")
    print("=" * 50)
    print()
    
    try:
        # 运行各项测试
        test_basic_logging()
        test_llm_call_logging()
        test_tool_call_logging()
        test_user_interaction_logging()
        test_memory_compression_logging()
        simulate_agent_session()
        test_log_file_creation()
        
        print("🎉 所有日志测试完成！")
        print("\n💡 提示:")
        print("  - 查看控制台输出了解日志格式")
        print("  - 检查 logs/ 目录查看日志文件")
        print("  - 使用 tail -f logs/latest.log 实时查看日志")
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()