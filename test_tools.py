#!/usr/bin/env python3
"""
Tool功能测试脚本

测试日期时间工具和计算器工具的功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tools.datetime_tool import DateTimeTool, CalculatorTool
from tools.manager import ToolManager
import json

def test_datetime_tool():
    """测试日期时间工具"""
    print("🕐 DateTimeTool 功能测试")
    print("=" * 40)
    
    tool = DateTimeTool()
    
    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print()
    
    # 测试不同格式
    test_cases = [
        {"format": "full"},
        {"format": "date"}, 
        {"format": "time"},
        {"format": "chinese"},
        {"format": "iso"}
    ]
    
    for i, params in enumerate(test_cases, 1):
        print(f"测试 {i}: {params}")
        result = tool.execute(**params)
        print(f"  成功: {result['success']}")
        print(f"  消息: {result['message']}")
        if result['success']:
            print(f"  数据: {result['data']}")
        print()

def test_calculator_tool():
    """测试计算器工具"""
    print("🧮 CalculatorTool 功能测试")
    print("=" * 40)
    
    tool = CalculatorTool()
    
    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print()
    
    # 测试各种计算
    test_expressions = [
        "2 + 3",
        "10 * 5",
        "100 / 4",
        "2 ** 3",
        "sqrt(16)",
        "sin(pi/2)",
        "abs(-10)",
        "max(1, 2, 3, 4, 5)",
        "1 + 2 * 3",
        "10 / 0",  # 测试除零错误
        "invalid_expr",  # 测试语法错误
    ]
    
    for i, expr in enumerate(test_expressions, 1):
        print(f"测试 {i}: {expr}")
        result = tool.execute(expression=expr)
        print(f"  成功: {result['success']}")
        print(f"  消息: {result['message']}")
        if result['success']:
            print(f"  结果: {result['data']}")
        print()

def test_tool_manager():
    """测试工具管理器"""
    print("🔧 ToolManager 功能测试")
    print("=" * 40)
    
    manager = ToolManager()
    
    print("可用工具:")
    tools = manager.get_available_tools()
    for tool_name in tools:
        print(f"  - {tool_name}")
    print()
    
    print("工具总数:", len(tools))
    print()
    
    print("工具摘要:")
    print(manager.get_tools_summary())
    print()
    
    print("OpenAI Function格式:")
    llm_tools = manager.get_tools_for_llm()
    for tool in llm_tools:
        print(f"  {tool['function']['name']}: {tool['function']['description'][:50]}...")
    print()

def test_function_call_simulation():
    """模拟Function Call测试"""
    print("📞 Function Call 模拟测试")
    print("=" * 40)
    
    manager = ToolManager()
    
    # 模拟LLM返回的function call
    test_calls = [
        {
            "name": "get_datetime",
            "arguments": '{"format": "chinese"}'
        },
        {
            "name": "calculate", 
            "arguments": '{"expression": "15 + 25 * 2"}'
        },
        {
            "name": "get_datetime",
            "arguments": '{"format": "date"}'
        },
        {
            "name": "nonexistent_tool",
            "arguments": '{"param": "value"}'
        }
    ]
    
    for i, call in enumerate(test_calls, 1):
        print(f"测试调用 {i}: {call['name']}")
        print(f"  参数: {call['arguments']}")
        
        result = manager.parse_function_call(call)
        
        print(f"  成功: {result['success']}")
        print(f"  消息: {result['message']}")
        if result['success'] and result['data']:
            print(f"  结果: {result['data']}")
        print()

if __name__ == "__main__":
    print("🧪 Agent Tools 功能测试")
    print("=" * 50)
    print()
    
    try:
        test_datetime_tool()
        print()
        
        test_calculator_tool()
        print()
        
        test_tool_manager()
        print()
        
        test_function_call_simulation()
        
        print("🎉 所有测试完成！")
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()