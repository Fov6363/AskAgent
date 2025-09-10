#!/usr/bin/env python3
"""
Planner架构测试脚本

测试SimplePlanner和TaskExecutor的功能，以及整体的Planner架构
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent.planner import SimplePlanner
from agent.executor import TaskExecutor
from agent.task import Task, Plan, TaskType, TaskStatus
from tools.manager import ToolManager
from utils.api_client import LLMClient
from utils.logger import get_logger
import time


def test_task_creation():
    """测试任务创建和管理"""
    print("📋 任务创建和管理测试")
    print("=" * 40)
    
    # 创建几个测试任务
    task1 = Task(
        description="获取当前时间",
        task_type=TaskType.TOOL_CALL,
        priority=1,
        tools_required=["get_datetime"],
        estimated_duration=2.0
    )
    
    task2 = Task(
        description="分析今天的天气",
        task_type=TaskType.ANALYSIS,
        priority=2,
        dependencies=[task1.id],
        estimated_duration=3.0
    )
    
    task3 = Task(
        description="推荐穿搭建议",
        task_type=TaskType.SYNTHESIS,
        priority=3,
        dependencies=[task2.id],
        estimated_duration=2.5
    )
    
    # 创建计划
    plan = Plan(description="天气分析和穿搭推荐")
    plan.add_task(task1)
    plan.add_task(task2)
    plan.add_task(task3)
    
    print(f"✅ 创建计划: {plan.description}")
    print(f"   - 任务数量: {len(plan.tasks)}")
    print(f"   - 计划ID: {plan.plan_id}")
    
    # 测试依赖关系
    executable = plan.get_executable_tasks()
    print(f"   - 可执行任务: {[t.id for t in executable]}")
    
    # 模拟任务完成
    task1.start()
    time.sleep(0.1)
    task1.complete("当前时间: 2025年9月10日")
    
    executable = plan.get_executable_tasks()
    print(f"   - 任务1完成后可执行: {[t.id for t in executable]}")
    
    print("✅ 任务创建和管理测试完成\n")
    return plan


def test_planner_complexity_analysis(llm_client):
    """测试规划器的复杂度分析功能"""
    print("🧠 规划器复杂度分析测试")
    print("=" * 40)
    
    planner = SimplePlanner(llm_client)
    
    # 测试不同复杂度的查询
    test_queries = [
        ("今天是哪一天？", "simple"),
        ("帮我分析一下今天的天气情况", "medium"),
        ("请帮我制定一个完整的健身计划，包括训练安排、饮食建议，并且分析我的身体状况", "complex"),
        ("计算15+25*2等于多少？", "simple"),
        ("研究人工智能在医疗领域的应用并且分析未来发展趋势", "complex")
    ]
    
    for query, expected in test_queries:
        complexity = planner._analyze_complexity(query)
        print(f"查询: '{query[:30]}...' | 复杂度: {complexity} | 预期: {expected}")
        if complexity == expected:
            print("  ✅ 分析正确")
        else:
            print("  ⚠️ 分析偏差")
    
    print("✅ 复杂度分析测试完成\n")


def test_task_type_identification(llm_client):
    """测试任务类型识别"""
    print("🎯 任务类型识别测试")
    print("=" * 40)
    
    planner = SimplePlanner(llm_client)
    
    test_cases = [
        ("今天是几号？", TaskType.TOOL_CALL),
        ("计算100*50等于多少", TaskType.TOOL_CALL),
        ("分析这个产品的优缺点", TaskType.ANALYSIS),
        ("帮我制定学习计划", TaskType.MULTI_STEP),
        ("研究区块链技术的发展", TaskType.RESEARCH),
        ("你好，介绍一下自己", TaskType.SIMPLE_QUERY)
    ]
    
    for query, expected_type in test_cases:
        identified_type = planner._identify_task_type(query)
        print(f"查询: '{query}' | 识别: {identified_type.value} | 预期: {expected_type.value}")
        if identified_type == expected_type:
            print("  ✅ 识别正确")
        else:
            print("  ⚠️ 识别偏差")
    
    print("✅ 任务类型识别测试完成\n")


def test_tool_requirement_identification(llm_client):
    """测试工具需求识别"""
    print("🔧 工具需求识别测试")
    print("=" * 40)
    
    planner = SimplePlanner(llm_client)
    available_tools = ["get_datetime", "calculate", "search", "analyze"]
    
    test_cases = [
        ("现在是几点？", ["get_datetime"]),
        ("计算2+3*4", ["calculate"]),
        ("今天是哪一天，然后帮我计算一下工资", ["get_datetime", "calculate"]),
        ("分析一下这个问题", ["analyze"]),
        ("你好", [])
    ]
    
    for query, expected_tools in test_cases:
        identified_tools = planner._identify_required_tools(query, available_tools)
        print(f"查询: '{query}' | 识别工具: {identified_tools} | 预期: {expected_tools}")
        
        # 检查是否包含预期工具
        match = set(identified_tools) >= set(expected_tools)
        if match:
            print("  ✅ 识别正确")
        else:
            print("  ⚠️ 识别不完整")
    
    print("✅ 工具需求识别测试完成\n")


def test_simple_plan_creation(llm_client):
    """测试简单计划创建"""
    print("📝 简单计划创建测试")
    print("=" * 40)
    
    planner = SimplePlanner(llm_client)
    available_tools = ["get_datetime", "calculate"]
    
    test_queries = [
        "今天是哪一天？",
        "计算15+25*2等于多少？",
        "你好，介绍一下自己"
    ]
    
    for query in test_queries:
        plan = planner.create_plan(query, available_tools)
        print(f"查询: '{query}'")
        print(f"  - 计划ID: {plan.plan_id}")
        print(f"  - 任务数: {len(plan.tasks)}")
        print(f"  - 描述: {plan.description}")
        
        for i, task in enumerate(plan.tasks, 1):
            print(f"    任务{i}: {task.description}")
            print(f"      类型: {task.task_type.value}")
            print(f"      所需工具: {task.tools_required}")
        print()
    
    print("✅ 简单计划创建测试完成\n")


def test_task_execution(llm_client):
    """测试任务执行"""
    print("⚡ 任务执行测试")
    print("=" * 40)
    
    # 初始化组件
    tool_manager = ToolManager()
    executor = TaskExecutor(llm_client, tool_manager)
    
    # 创建测试任务
    datetime_task = Task(
        description="获取当前日期和时间",
        task_type=TaskType.TOOL_CALL,
        tools_required=["get_datetime"]
    )
    
    calculate_task = Task(
        description="计算25+17*3的结果",
        task_type=TaskType.TOOL_CALL,
        tools_required=["calculate"]
    )
    
    simple_task = Task(
        description="介绍一下Python语言的特点",
        task_type=TaskType.SIMPLE_QUERY
    )
    
    test_tasks = [datetime_task, calculate_task, simple_task]
    
    for task in test_tasks:
        print(f"执行任务: {task.description}")
        result = executor.execute_task(task, max_tokens=200, temperature=0.7)
        
        if result["success"]:
            print(f"  ✅ 执行成功，耗时: {result['duration']:.2f}秒")
            print(f"  结果类型: {type(result['result'])}")
            if isinstance(result["result"], dict) and "answer" in result["result"]:
                print(f"  回答: {result['result']['answer'][:100]}...")
                if result["result"].get("tools_used"):
                    print(f"  使用工具: {result['result']['tools_used']}")
            elif isinstance(result["result"], str):
                print(f"  回答: {result['result'][:100]}...")
        else:
            print(f"  ❌ 执行失败: {result['error_message']}")
        print()
    
    print("✅ 任务执行测试完成\n")


def test_full_planner_workflow(llm_client):
    """测试完整的Planner工作流"""
    print("🔄 完整Planner工作流测试")
    print("=" * 40)
    
    # 初始化组件
    planner = SimplePlanner(llm_client)
    tool_manager = ToolManager()
    executor = TaskExecutor(llm_client, tool_manager)
    available_tools = tool_manager.get_available_tools()
    
    # 测试查询
    test_query = "请告诉我现在的时间，然后帮我计算一下15+25*2等于多少"
    
    print(f"测试查询: {test_query}")
    
    # 1. 创建计划
    print("\n1️⃣ 创建计划...")
    plan = planner.create_plan(test_query, available_tools)
    print(f"   计划创建完成，包含 {len(plan.tasks)} 个任务")
    
    for i, task in enumerate(plan.tasks, 1):
        print(f"   任务{i}: {task.description}")
        print(f"      类型: {task.task_type.value}")
        print(f"      工具: {task.tools_required}")
    
    # 2. 执行计划
    print("\n2️⃣ 执行计划...")
    execution_summary = executor.execute_plan(plan, max_tokens=300, temperature=0.7)
    
    print(f"   计划执行完成:")
    print(f"   - 总任务数: {execution_summary['total_tasks']}")
    print(f"   - 完成任务: {execution_summary['completed_tasks']}")
    print(f"   - 失败任务: {execution_summary['failed_tasks']}")
    print(f"   - 完成率: {execution_summary['completion_rate']:.1%}")
    print(f"   - 总耗时: {execution_summary['total_duration']:.2f}秒")
    
    # 3. 显示结果
    print("\n3️⃣ 任务结果:")
    for i, task_result in enumerate(execution_summary['task_results'], 1):
        print(f"   任务{i} ({'成功' if task_result['success'] else '失败'}):")
        if task_result['success']:
            result = task_result['result']
            if isinstance(result, dict) and "answer" in result:
                print(f"      回答: {result['answer'][:100]}...")
                if result.get('tools_used'):
                    print(f"      使用工具: {result['tools_used']}")
            elif isinstance(result, str):
                print(f"      回答: {result[:100]}...")
        else:
            print(f"      错误: {task_result['error_message']}")
    
    print("\n✅ 完整工作流测试完成\n")
    return execution_summary


def main():
    """主测试函数"""
    print("🧪 Planner架构测试套件")
    print("=" * 50)
    print()
    
    # 注意：这个测试需要有效的API密钥
    print("⚠️  注意：部分测试需要有效的API密钥和网络连接")
    
    # 检查环境变量
    import config
    api_key = config.DEEPSEEK_API_KEY
    if not api_key:
        print("❌ 未找到DEEPSEEK_API_KEY，跳过需要LLM的测试")
        print("   请在.env文件中设置DEEPSEEK_API_KEY来运行完整测试")
        print()
        
        # 只运行不需要LLM的测试
        print("运行基础测试...")
        test_task_creation()
        return
    
    # 初始化LLM客户端
    llm_client = LLMClient(
        api_key=api_key,
        model="deepseek-chat",
        base_url="https://api.deepseek.com/v1"
    )
    
    try:
        # 运行所有测试
        test_task_creation()
        test_planner_complexity_analysis(llm_client)
        test_task_type_identification(llm_client)
        test_tool_requirement_identification(llm_client)
        test_simple_plan_creation(llm_client)
        test_task_execution(llm_client)
        test_full_planner_workflow(llm_client)
        
        print("🎉 所有测试完成！")
        print()
        print("💡 提示:")
        print("  - 现在可以运行 streamlit run app.py 来体验Planner架构")
        print("  - 尝试复杂查询来看到任务分解效果")
        print("  - 在侧边栏查看计划执行状态")
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()