"""任务执行器实现"""
from typing import Dict, Any, Optional, List
from agent.task import Task, Plan, TaskStatus, TaskType
from tools.manager import ToolManager
from utils.api_client import LLMClient
from utils.logger import get_logger
import json
import time


class TaskExecutor:
    """任务执行器 - 负责执行具体的任务"""
    
    def __init__(self, llm_client: LLMClient, tool_manager: ToolManager):
        self.llm_client = llm_client
        self.tool_manager = tool_manager
        self.logger = get_logger("TaskExecutor")
    
    def execute_plan(self, plan: Plan, max_tokens: int = 1000, temperature: float = 0.7) -> Dict[str, Any]:
        """执行整个计划"""
        self.logger.logger.info(f"🚀 开始执行计划 {plan.plan_id}, 包含 {len(plan.tasks)} 个任务")
        
        results = []
        total_start_time = time.time()
        
        # 按任务依赖关系执行
        while not plan.is_completed:
            executable_tasks = plan.get_executable_tasks()
            
            if not executable_tasks:
                # 检查是否有失败的任务导致无法继续
                if plan.failed_tasks:
                    self.logger.logger.error(f"存在失败任务，无法继续执行计划")
                    break
                else:
                    self.logger.logger.info("所有任务已完成")
                    break
            
            # 执行第一个可执行的任务
            task = executable_tasks[0]
            self.logger.logger.info(f"📋 执行任务 {task.id}: {task.description}")
            
            result = self.execute_task(task, max_tokens, temperature)
            results.append(result)
            
            # 如果任务执行失败且没有重试机制，跳过依赖此任务的其他任务
            if result["success"] == False and not result.get("retry_available"):
                self._skip_dependent_tasks(plan, task.id)
        
        total_duration = time.time() - total_start_time
        
        # 生成计划执行摘要
        summary = {
            "plan_id": plan.plan_id,
            "total_duration": total_duration,
            "total_tasks": len(plan.tasks),
            "completed_tasks": len([t for t in plan.tasks if t.is_completed]),
            "failed_tasks": len([t for t in plan.tasks if t.is_failed]),
            "completion_rate": plan.completion_rate,
            "task_results": results
        }
        
        self.logger.logger.info(f"✅ 计划执行完成，完成率: {plan.completion_rate:.1%}, 总耗时: {total_duration:.2f}秒")
        
        return summary
    
    def execute_task(self, task: Task, max_tokens: int = 1000, temperature: float = 0.7) -> Dict[str, Any]:
        """执行单个任务"""
        task.start()
        
        self.logger.logger.info(f"⚡ 开始执行任务 {task.id} ({task.task_type.value}): {task.description[:50]}...")
        
        try:
            result = None
            
            # 根据任务类型选择执行策略
            if task.task_type == TaskType.SIMPLE_QUERY:
                result = self._execute_simple_query(task, max_tokens, temperature)
            elif task.task_type == TaskType.TOOL_CALL:
                result = self._execute_tool_call_task(task, max_tokens, temperature)
            elif task.task_type == TaskType.ANALYSIS:
                result = self._execute_analysis_task(task, max_tokens, temperature)
            elif task.task_type == TaskType.MULTI_STEP:
                result = self._execute_multi_step_task(task, max_tokens, temperature)
            elif task.task_type == TaskType.RESEARCH:
                result = self._execute_research_task(task, max_tokens, temperature)
            elif task.task_type == TaskType.SYNTHESIS:
                result = self._execute_synthesis_task(task, max_tokens, temperature)
            else:
                # 默认处理方式
                result = self._execute_simple_query(task, max_tokens, temperature)
            
            # 记录成功结果
            task.complete(result)
            
            execution_result = {
                "task_id": task.id,
                "success": True,
                "result": result,
                "duration": task.duration,
                "task_type": task.task_type.value
            }
            
            self.logger.logger.info(f"✅ 任务 {task.id} 执行成功，耗时 {task.duration:.2f}秒")
            
            return execution_result
            
        except Exception as e:
            # 记录失败结果
            error_message = str(e)
            task.fail(error_message)
            
            execution_result = {
                "task_id": task.id,
                "success": False,
                "error_message": error_message,
                "duration": task.duration,
                "task_type": task.task_type.value,
                "retry_available": True  # 可以重试
            }
            
            self.logger.logger.error(f"❌ 任务 {task.id} 执行失败: {error_message}")
            
            return execution_result
    
    def _execute_simple_query(self, task: Task, max_tokens: int, temperature: float) -> str:
        """执行简单查询任务"""
        messages = [
            {"role": "user", "content": task.description}
        ]
        
        response = self.llm_client.simple_chat_completion(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return response
    
    def _execute_tool_call_task(self, task: Task, max_tokens: int, temperature: float) -> Dict[str, Any]:
        """执行需要工具调用的任务"""
        # 获取可用工具
        available_tools = self.tool_manager.get_tools_for_llm()
        
        messages = [
            {"role": "user", "content": task.description}
        ]
        
        # 调用LLM，可能触发工具调用
        llm_response = self.llm_client.chat_completion(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            tools=available_tools
        )
        
        # 处理工具调用
        if llm_response.get("tool_calls"):
            tool_results = []
            
            for tool_call in llm_response["tool_calls"]:
                try:
                    # 执行工具调用
                    tool_result = self.tool_manager.parse_function_call({
                        "name": tool_call["name"],
                        "arguments": tool_call["arguments"]
                    })
                    tool_results.append({
                        "tool": tool_call["name"],
                        "result": tool_result
                    })
                    
                except Exception as tool_error:
                    tool_results.append({
                        "tool": tool_call["name"],
                        "error": str(tool_error)
                    })
            
            # 让LLM基于工具结果生成最终回答
            messages.append({
                "role": "assistant",
                "content": llm_response.get("content", ""),
                "tool_calls": [
                    {
                        "id": tc["id"],
                        "type": "function",
                        "function": {
                            "name": tc["name"], 
                            "arguments": tc["arguments"]
                        }
                    } for tc in llm_response["tool_calls"]
                ]
            })
            
            # 添加工具结果
            for i, tool_result in enumerate(tool_results):
                messages.append({
                    "role": "tool",
                    "tool_call_id": llm_response["tool_calls"][i]["id"],
                    "name": llm_response["tool_calls"][i]["name"],
                    "content": json.dumps(tool_result["result"] if "result" in tool_result else {"error": tool_result["error"]}, ensure_ascii=False)
                })
            
            # 获取最终回答
            final_response = self.llm_client.simple_chat_completion(
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return {
                "answer": final_response,
                "tools_used": [tr["tool"] for tr in tool_results],
                "tool_results": tool_results
            }
        else:
            # 没有工具调用，直接返回LLM响应
            return {
                "answer": llm_response.get("content", ""),
                "tools_used": [],
                "tool_results": []
            }
    
    def _execute_analysis_task(self, task: Task, max_tokens: int, temperature: float) -> str:
        """执行分析类任务"""
        analysis_prompt = f"""请对以下内容进行详细分析：

{task.description}

请从以下角度进行分析：
1. 关键要点识别
2. 深入分析和解释
3. 相关建议或结论

请提供结构化的分析结果。"""
        
        messages = [
            {"role": "user", "content": analysis_prompt}
        ]
        
        response = self.llm_client.simple_chat_completion(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return response
    
    def _execute_multi_step_task(self, task: Task, max_tokens: int, temperature: float) -> str:
        """执行多步骤任务"""
        multi_step_prompt = f"""请按步骤处理以下任务：

{task.description}

请：
1. 分解任务的具体步骤
2. 逐步执行每个步骤
3. 提供每步的结果
4. 给出最终的综合结果

请以清晰的步骤格式呈现。"""
        
        messages = [
            {"role": "user", "content": multi_step_prompt}
        ]
        
        response = self.llm_client.simple_chat_completion(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return response
    
    def _execute_research_task(self, task: Task, max_tokens: int, temperature: float) -> str:
        """执行研究类任务"""
        research_prompt = f"""请对以下主题进行深入研究：

{task.description}

请从以下方面进行研究：
1. 背景和现状
2. 关键概念和定义  
3. 主要观点和理论
4. 实际应用和案例
5. 发展趋势和前景

请提供全面而深入的研究结果。"""
        
        messages = [
            {"role": "user", "content": research_prompt}
        ]
        
        response = self.llm_client.simple_chat_completion(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return response
    
    def _execute_synthesis_task(self, task: Task, max_tokens: int, temperature: float) -> str:
        """执行综合类任务"""
        # 获取相关的其他任务结果作为上下文
        context_info = ""
        if task.parameters.get("related_results"):
            context_info = f"\n\n相关信息：\n{task.parameters['related_results']}"
        
        synthesis_prompt = f"""请综合分析以下内容：

{task.description}{context_info}

请：
1. 整合所有相关信息
2. 识别关键模式和联系
3. 得出综合性结论
4. 提供实用的建议

请提供结构化的综合分析结果。"""
        
        messages = [
            {"role": "user", "content": synthesis_prompt}
        ]
        
        response = self.llm_client.simple_chat_completion(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return response
    
    def _skip_dependent_tasks(self, plan: Plan, failed_task_id: str):
        """跳过依赖失败任务的其他任务"""
        for task in plan.tasks:
            if failed_task_id in task.dependencies and task.can_execute:
                task.skip(f"依赖的任务 {failed_task_id} 执行失败")
                self.logger.logger.warning(f"跳过任务 {task.id}，因为依赖的任务 {failed_task_id} 失败")
    
    def get_execution_status(self, plan: Plan) -> Dict[str, Any]:
        """获取计划执行状态"""
        return {
            "plan_id": plan.plan_id,
            "total_tasks": len(plan.tasks),
            "completed_tasks": len([t for t in plan.tasks if t.is_completed]),
            "failed_tasks": len([t for t in plan.tasks if t.is_failed]),
            "pending_tasks": len([t for t in plan.tasks if t.can_execute]),
            "completion_rate": plan.completion_rate,
            "is_completed": plan.is_completed,
            "failed_task_details": [
                {"id": t.id, "description": t.description, "error": t.error_message}
                for t in plan.failed_tasks
            ]
        }