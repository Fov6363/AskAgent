"""简单规划器实现"""
from typing import List, Dict, Any, Optional
from agent.task import Task, Plan, TaskType, TaskStatus
from utils.logger import get_logger
from utils.api_client import LLMClient
import json
import re


class SimplePlanner:
    """简单规划器 - 负责任务分解和计划制定"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        self.logger = get_logger("SimplePlanner")
        
        # 任务识别模式
        self.task_patterns = {
            TaskType.TOOL_CALL: [
                r'今天|现在|时间|日期',
                r'计算|算|数学|加减乘除',
                r'查询|搜索|找|获取.*信息'
            ],
            TaskType.ANALYSIS: [
                r'分析|比较|评估|总结',
                r'怎么样|如何|为什么',
                r'优缺点|优势|劣势'
            ],
            TaskType.MULTI_STEP: [
                r'帮我.*并且.*',
                r'首先.*然后.*',
                r'步骤|流程|过程',
                r'制作|开发|实现.*功能'
            ],
            TaskType.RESEARCH: [
                r'研究|调研|了解.*领域',
                r'最新|发展|趋势',
                r'技术|方法|解决方案'
            ]
        }
    
    def create_plan(self, user_query: str, available_tools: List[str] = None) -> Plan:
        """根据用户查询创建执行计划"""
        self.logger.logger.info(f"🎯 开始为查询创建计划: {user_query[:50]}...")
        
        try:
            # 1. 分析查询复杂度
            complexity_level = self._analyze_complexity(user_query)
            self.logger.logger.info(f"📊 查询复杂度级别: {complexity_level}")
            
            # 2. 根据复杂度选择规划策略
            if complexity_level == "simple":
                plan = self._create_simple_plan(user_query, available_tools)
            elif complexity_level == "medium":
                plan = self._create_medium_plan(user_query, available_tools)
            else:
                plan = self._create_complex_plan(user_query, available_tools)
            
            self.logger.logger.info(f"📋 计划创建完成，包含 {len(plan.tasks)} 个任务")
            return plan
            
        except Exception as e:
            self.logger.logger.error(f"计划创建失败: {str(e)}")
            # 创建默认的简单计划
            return self._create_fallback_plan(user_query)
    
    def _analyze_complexity(self, query: str) -> str:
        """分析查询复杂度"""
        
        # 简单指标计数
        complexity_indicators = {
            "multi_questions": len(re.findall(r'[？?]', query)) > 1,
            "conjunctions": bool(re.search(r'并且|而且|同时|另外|还要|以及', query)),
            "step_words": bool(re.search(r'步骤|流程|过程|首先|然后|最后', query)),
            "multiple_tasks": bool(re.search(r'帮我.*和.*|做.*还要.*', query)),
            "analysis_words": bool(re.search(r'分析|比较|总结|评估|研究', query)),
            "long_query": len(query) > 50
        }
        
        complexity_score = sum(complexity_indicators.values())
        
        if complexity_score >= 3:
            return "complex"
        elif complexity_score >= 1:
            return "medium" 
        else:
            return "simple"
    
    def _create_simple_plan(self, query: str, available_tools: List[str] = None) -> Plan:
        """创建简单计划（单任务）"""
        plan = Plan(description=f"简单查询: {query}")
        
        task_type = self._identify_task_type(query)
        required_tools = self._identify_required_tools(query, available_tools or [])
        
        task = Task(
            description=query,
            task_type=task_type,
            priority=1,
            tools_required=required_tools,
            estimated_duration=5.0  # 预估5秒
        )
        
        plan.add_task(task)
        return plan
    
    def _create_medium_plan(self, query: str, available_tools: List[str] = None) -> Plan:
        """创建中等复杂度计划（2-3个任务）"""
        plan = Plan(description=f"中等复杂查询: {query}")
        
        # 使用LLM进行任务分解
        decomposition = self._decompose_with_llm(query, max_tasks=3)
        
        for i, task_desc in enumerate(decomposition):
            task_type = self._identify_task_type(task_desc)
            required_tools = self._identify_required_tools(task_desc, available_tools or [])
            
            task = Task(
                description=task_desc,
                task_type=task_type,
                priority=i + 1,
                tools_required=required_tools,
                estimated_duration=3.0 + i * 2.0
            )
            
            plan.add_task(task)
        
        return plan
    
    def _create_complex_plan(self, query: str, available_tools: List[str] = None) -> Plan:
        """创建复杂计划（多任务有依赖关系）"""
        plan = Plan(description=f"复杂查询: {query}")
        
        # 使用LLM进行详细的任务分解和依赖分析
        decomposition = self._decompose_with_llm(query, max_tasks=6, include_dependencies=True)
        
        task_id_map = {}  # 用于映射任务描述到任务ID
        
        for i, task_info in enumerate(decomposition):
            if isinstance(task_info, str):
                task_desc = task_info
                dependencies = []
            else:
                task_desc = task_info.get("description", f"任务 {i+1}")
                dependencies = task_info.get("dependencies", [])
            
            task_type = self._identify_task_type(task_desc)
            required_tools = self._identify_required_tools(task_desc, available_tools or [])
            
            task = Task(
                description=task_desc,
                task_type=task_type,
                priority=i + 1,
                tools_required=required_tools,
                estimated_duration=2.0 + i * 1.5
            )
            
            # 处理依赖关系
            if dependencies:
                for dep_desc in dependencies:
                    if dep_desc in task_id_map:
                        task.dependencies.append(task_id_map[dep_desc])
            
            task_id_map[task_desc] = task.id
            plan.add_task(task)
        
        return plan
    
    def _create_fallback_plan(self, query: str) -> Plan:
        """创建备用计划（出错时使用）"""
        plan = Plan(description=f"备用计划: {query}")
        
        task = Task(
            description=query,
            task_type=TaskType.SIMPLE_QUERY,
            priority=1,
            estimated_duration=3.0
        )
        
        plan.add_task(task)
        return plan
    
    def _decompose_with_llm(self, query: str, max_tasks: int = 3, include_dependencies: bool = False) -> List:
        """使用LLM进行任务分解"""
        
        system_prompt = f"""你是一个任务规划专家。请将用户的复杂查询分解为{max_tasks}个以内的具体子任务。

要求：
1. 每个子任务都应该是具体、可执行的
2. 子任务按逻辑顺序排列
3. 保持任务的完整性和连贯性
{"4. 如果任务之间有依赖关系，请说明" if include_dependencies else ""}

请用以下格式回复：
任务1：[具体描述]
任务2：[具体描述] 
...

示例：
用户：帮我分析一下今天的天气，并推荐合适的穿搭
任务1：获取今天的天气信息
任务2：根据天气情况分析温度和降水
任务3：基于天气分析推荐合适的穿搭建议"""

        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"请分解这个查询：{query}"}
            ]
            
            response = self.llm_client.simple_chat_completion(
                messages=messages,
                max_tokens=300,
                temperature=0.3
            )
            
            # 解析任务列表
            tasks = []
            lines = response.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line and ('任务' in line or line.startswith(('1.', '2.', '3.', '4.', '5.', '6.'))):
                    # 提取任务描述
                    if '：' in line:
                        task_desc = line.split('：', 1)[1].strip()
                    elif ':' in line:
                        task_desc = line.split(':', 1)[1].strip()
                    else:
                        task_desc = re.sub(r'^任务\d+[：:]?\s*', '', line).strip()
                    
                    if task_desc:
                        tasks.append(task_desc)
            
            if not tasks:
                # 如果解析失败，返回原查询
                tasks = [query]
            
            # 限制任务数量
            return tasks[:max_tasks]
            
        except Exception as e:
            self.logger.logger.warning(f"LLM任务分解失败: {str(e)}, 使用备用方案")
            return [query]
    
    def _identify_task_type(self, task_description: str) -> TaskType:
        """识别任务类型"""
        task_desc_lower = task_description.lower()
        
        # 按优先级检查模式
        for task_type, patterns in self.task_patterns.items():
            for pattern in patterns:
                if re.search(pattern, task_desc_lower):
                    return task_type
        
        # 默认返回简单查询
        return TaskType.SIMPLE_QUERY
    
    def _identify_required_tools(self, task_description: str, available_tools: List[str]) -> List[str]:
        """识别任务所需的工具"""
        required_tools = []
        task_desc_lower = task_description.lower()
        
        # 工具匹配规则
        tool_patterns = {
            "get_datetime": [r'时间|日期|今天|现在|什么时候'],
            "calculate": [r'计算|算|数学|加|减|乘|除|求和'],
            "search": [r'搜索|查找|查询|搜|找'],
            "analyze": [r'分析|比较|评估']
        }
        
        for tool_name in available_tools:
            # 检查工具是否在模式中
            patterns = tool_patterns.get(tool_name, [])
            for pattern in patterns:
                if re.search(pattern, task_desc_lower):
                    if tool_name not in required_tools:
                        required_tools.append(tool_name)
                    break
        
        return required_tools
    
    def adjust_plan(self, plan: Plan, execution_result: Dict[str, Any]) -> Plan:
        """根据执行结果调整计划"""
        self.logger.logger.info(f"🔄 调整计划 {plan.plan_id}")
        
        if execution_result.get("success") == False:
            # 任务执行失败，添加重试或替代任务
            failed_task_id = execution_result.get("task_id")
            error_message = execution_result.get("error_message", "")
            
            if failed_task_id:
                failed_task = plan.get_task_by_id(failed_task_id)
                if failed_task:
                    # 创建重试任务或替代方案
                    retry_task = Task(
                        description=f"重新执行: {failed_task.description}",
                        task_type=failed_task.task_type,
                        priority=failed_task.priority,
                        tools_required=failed_task.tools_required.copy(),
                        parameters={"retry_for": failed_task_id, "original_error": error_message}
                    )
                    plan.add_task(retry_task)
                    
                    self.logger.logger.info(f"为失败任务 {failed_task_id} 添加重试任务")
        
        elif execution_result.get("needs_more_info"):
            # 需要更多信息，添加补充任务
            additional_task = Task(
                description="收集补充信息",
                task_type=TaskType.RESEARCH,
                priority=1,  # 高优先级
                parameters={"additional_info_for": execution_result.get("task_id")}
            )
            plan.add_task(additional_task)
            
            self.logger.logger.info("添加补充信息收集任务")
        
        return plan