"""Agent核心逻辑"""
from utils.api_client import LLMClient
from agent.memory import SmartMemory
from agent.prompts import SYSTEM_PROMPT, ERROR_MESSAGE
from tools.manager import ToolManager
from utils.logger import get_logger
from agent.planner import SimplePlanner
from agent.executor import TaskExecutor
from agent.task import Plan, Task, TaskType
from typing import Optional, Dict, List, Any
import config
import json
import time


class QAAgent:
    def __init__(self, model_name: str, api_key: str, base_url: str, max_tokens: int = 1000, temperature: float = 0.7):
        """初始化问答Agent
        
        Args:
            model_name: 模型名称
            api_key: API密钥
            base_url: API基础URL
            max_tokens: 最大token数
            temperature: 生成温度
        """
        self.llm_client = LLMClient(api_key=api_key, model=model_name, base_url=base_url)
        self.memory = SmartMemory(
            max_messages=config.MEMORY_MAX_MESSAGES,
            compress_threshold=config.MEMORY_COMPRESS_THRESHOLD,
            compress_to=config.MEMORY_COMPRESS_TO
        )
        self.max_tokens = max_tokens
        self.temperature = temperature
        
        # 初始化工具管理器
        self.tool_manager = ToolManager()
        
        # 初始化日志器
        self.logger = get_logger("QAAgent")
        
        # 设置SmartMemory的LLM客户端用于对话总结
        self.memory.set_llm_client(self.llm_client)
        
        # 初始化Planner架构组件
        self.planner = SimplePlanner(self.llm_client)
        self.executor = TaskExecutor(self.llm_client, self.tool_manager)
        
        # 当前执行的计划
        self.current_plan: Optional[Plan] = None
        
        # 记录Agent初始化
        self.logger.logger.info(f"QAAgent初始化完成 - 模型: {model_name}, 工具数量: {len(self.tool_manager.tools)}, 架构: Planner")
        
        # 添加增强的系统提示
        enhanced_system_prompt = f"""{SYSTEM_PROMPT}

你现在拥有以下工具可以使用：
{self.tool_manager.get_tools_summary()}

当用户的问题需要获取实时信息、执行计算或其他特定功能时，你应该主动使用相应的工具。
使用工具后，请基于工具返回的结果为用户提供准确的回答。"""
        
        self.memory.add_message("system", enhanced_system_prompt)
    
    def ask(self, question: str) -> str:
        """向Agent提问 (Planner架构)
        
        Args:
            question: 用户问题
            
        Returns:
            Agent的回答
        """
        # 记录会话开始时间
        session_start_time = time.time()
        
        if not question.strip():
            return "请输入一个有效的问题。"
        
        self.logger.logger.info(f"🗣️ 收到用户问题: {question[:100]}{'...' if len(question) > 100 else ''}")
        
        # 添加用户问题到记忆
        self.memory.add_message("user", question)
        
        try:
            # 1. 规划阶段：创建执行计划
            available_tool_names = self.tool_manager.get_available_tools()
            plan = self.planner.create_plan(question, available_tool_names)
            self.current_plan = plan
            
            self.logger.logger.info(f"📋 创建执行计划: {plan.description}, 任务数: {len(plan.tasks)}")
            
            # 2. 执行阶段：执行计划
            execution_summary = self.executor.execute_plan(
                plan=plan,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # 3. 综合结果
            final_answer = self._synthesize_plan_results(plan, execution_summary)
            tools_used = self._extract_tools_used(execution_summary)
            
            # 记录会话总耗时
            session_duration = time.time() - session_start_time
            
            # 添加最终回答到记忆
            if final_answer:
                self.memory.add_message("assistant", final_answer)
                
                # 记录完整的用户交互日志
                self.logger.log_user_interaction(
                    user_input=question,
                    agent_response=final_answer,
                    tools_used=tools_used,
                    duration=session_duration
                )
                
                return final_answer
            else:
                self.logger.logger.error("计划执行后无法生成回答")
                return ERROR_MESSAGE
                
        except Exception as e:
            session_duration = time.time() - session_start_time
            error_msg = f"处理问题时出错: {str(e)}"
            self.logger.logger.error(f"会话处理异常 (耗时{session_duration:.2f}s): {str(e)}")
            return error_msg
    
    def _synthesize_plan_results(self, plan: Plan, execution_summary: Dict[str, Any]) -> str:
        """综合计划执行结果生成最终回答
        
        Args:
            plan: 执行的计划
            execution_summary: 执行摘要
            
        Returns:
            综合后的最终回答
        """
        try:
            # 收集所有成功任务的结果
            successful_results = []
            for task_result in execution_summary.get("task_results", []):
                if task_result.get("success"):
                    result = task_result.get("result")
                    if isinstance(result, dict) and "answer" in result:
                        successful_results.append(result["answer"])
                    elif isinstance(result, str):
                        successful_results.append(result)
            
            if not successful_results:
                return "抱歉，无法处理您的问题，所有任务都未能成功完成。"
            
            # 如果只有一个结果，直接返回
            if len(successful_results) == 1:
                return successful_results[0]
            
            # 多个结果需要综合
            synthesis_prompt = f"""请综合以下多个任务的执行结果，为用户提供一个完整、连贯的回答：

任务结果：
{"".join(f"{i+1}. {result}\n" for i, result in enumerate(successful_results))}

请提供一个统一、完整的回答。"""
            
            messages = [
                {"role": "user", "content": synthesis_prompt}
            ]
            
            synthesized_answer = self.llm_client.simple_chat_completion(
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=0.3  # 降低温度确保结果稳定
            )
            
            return synthesized_answer
            
        except Exception as e:
            self.logger.logger.error(f"结果综合失败: {str(e)}")
            # 回退到简单拼接
            if successful_results:
                return "\n\n".join(successful_results)
            return "处理过程中出现错误，无法生成回答。"
    
    def _extract_tools_used(self, execution_summary: Dict[str, Any]) -> List[str]:
        """从执行摘要中提取使用的工具列表
        
        Args:
            execution_summary: 执行摘要
            
        Returns:
            使用的工具列表
        """
        tools_used = []
        for task_result in execution_summary.get("task_results", []):
            if task_result.get("success"):
                result = task_result.get("result")
                if isinstance(result, dict) and "tools_used" in result:
                    tools_used.extend(result["tools_used"])
        
        # 去重并返回
        return list(set(tools_used))

    def _handle_tool_calls(self, llm_response: Dict[str, Any], original_messages: List[Dict]) -> tuple[str, List[str]]:
        """处理工具调用流程
        
        Returns:
            tuple: (最终回答, 使用的工具列表)
        """
        try:
            tool_calls = llm_response.get("tool_calls", [])
            tool_results = []
            used_tools = []
            
            self.logger.logger.info(f"🔧 开始处理 {len(tool_calls)} 个工具调用")
            
            # 执行所有工具调用
            for i, tool_call in enumerate(tool_calls, 1):
                tool_name = tool_call["name"]
                used_tools.append(tool_name)
                
                self.logger.logger.info(f"🛠️ 执行工具 {i}/{len(tool_calls)}: {tool_name}")
                
                # 记录工具调用开始时间
                tool_start_time = time.time()
                
                try:
                    # 解析参数
                    arguments = json.loads(tool_call["arguments"]) if isinstance(tool_call["arguments"], str) else tool_call["arguments"]
                    
                    tool_result = self.tool_manager.parse_function_call({
                        "name": tool_name,
                        "arguments": tool_call["arguments"]
                    })
                    
                    # 计算工具执行耗时
                    tool_duration = time.time() - tool_start_time
                    
                    # 记录详细的工具调用日志
                    self.logger.log_tool_call(
                        tool_name=tool_name,
                        arguments=arguments,
                        result=tool_result,
                        duration=tool_duration
                    )
                    
                except Exception as tool_error:
                    tool_duration = time.time() - tool_start_time
                    tool_result = {
                        "success": False,
                        "data": None,
                        "message": f"工具执行异常: {str(tool_error)}"
                    }
                    
                    self.logger.logger.error(f"工具 {tool_name} 执行失败 (耗时{tool_duration:.3f}s): {str(tool_error)}")
                
                tool_results.append({
                    "tool_call_id": tool_call["id"],
                    "name": tool_name,
                    "result": tool_result
                })
            
            # 构建包含工具结果的消息，让LLM基于工具结果生成最终回答
            messages_with_tools = original_messages.copy()
            
            # 添加助手的工具调用消息
            assistant_message = {
                "role": "assistant",
                "content": llm_response.get("content") or "",
                "tool_calls": [
                    {
                        "id": tc["id"],
                        "type": "function", 
                        "function": {
                            "name": tc["name"],
                            "arguments": tc["arguments"]
                        }
                    } for tc in tool_calls
                ]
            }
            messages_with_tools.append(assistant_message)
            
            # 添加工具执行结果
            for tool_result in tool_results:
                tool_message = {
                    "role": "tool",
                    "tool_call_id": tool_result["tool_call_id"],
                    "name": tool_result["name"],
                    "content": json.dumps(tool_result["result"], ensure_ascii=False)
                }
                messages_with_tools.append(tool_message)
            
            self.logger.logger.info(f"🔄 让LLM基于工具结果生成最终回答")
            
            # 让LLM基于工具结果生成最终回答
            final_response = self.llm_client.chat_completion(
                messages=messages_with_tools,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            final_content = final_response.get("content", "")
            self.logger.logger.info(f"✅ 工具调用流程完成，生成最终回答")
            
            return final_content, used_tools
            
        except Exception as e:
            error_msg = f"工具调用处理失败: {str(e)}"
            self.logger.logger.error(error_msg)
            return error_msg, []
    
    def clear_conversation(self):
        """清空对话历史"""
        self.memory.clear()
        self.clear_current_plan()  # 清空当前计划
        
        # 重新添加增强的系统提示
        enhanced_system_prompt = f"""{SYSTEM_PROMPT}

你现在拥有以下工具可以使用：
{self.tool_manager.get_tools_summary()}

当用户的问题需要获取实时信息、执行计算或其他特定功能时，你应该主动使用相应的工具。
使用工具后，请基于工具返回的结果为用户提供准确的回答。

注意：你现在使用Planner架构，会自动分解复杂任务并制定执行计划。"""
        self.memory.add_message("system", enhanced_system_prompt)
    
    def get_conversation_count(self) -> int:
        """获取对话轮数"""
        # 减去系统消息
        return max(0, self.memory.count() - 1)
    
    def test_connection(self) -> bool:
        """测试API连接"""
        return self.llm_client.test_connection()
    
    def update_settings(self, max_tokens: Optional[int] = None, temperature: Optional[float] = None):
        """更新生成设置"""
        if max_tokens is not None:
            self.max_tokens = max_tokens
        if temperature is not None:
            self.temperature = temperature
    
    def get_memory_info(self) -> Dict:
        """获取记忆统计信息"""
        if isinstance(self.memory, SmartMemory):
            info = self.memory.get_compression_info()
            info["memory_type"] = "SmartMemory"
        else:
            info = {
                "memory_type": "ConversationMemory",
                "current_message_count": self.memory.count(),
                "max_messages": getattr(self.memory, 'max_messages', 'Unknown')
            }
        return info
    
    def get_tools_info(self) -> Dict:
        """获取工具统计信息"""
        return {
            "available_tools": self.tool_manager.get_available_tools(),
            "tools_count": len(self.tool_manager.tools),
            "tools_summary": self.tool_manager.get_tools_summary()
        }
    
    def get_current_plan(self) -> Optional[Dict[str, Any]]:
        """获取当前执行计划的信息"""
        if self.current_plan:
            return self.current_plan.to_dict()
        return None
    
    def get_plan_status(self) -> Dict[str, Any]:
        """获取计划执行状态"""
        if self.current_plan:
            return self.executor.get_execution_status(self.current_plan)
        return {
            "message": "当前没有正在执行的计划",
            "has_plan": False
        }
    
    def clear_current_plan(self):
        """清空当前计划"""
        self.current_plan = None
        self.logger.logger.info("🗑️ 已清空当前计划")
    
    def get_agent_info(self) -> Dict[str, Any]:
        """获取Agent的全面信息"""
        return {
            "architecture": "Planner",
            "model": self.llm_client.model,
            "base_url": self.llm_client.base_url,
            "memory_info": self.get_memory_info(),
            "tools_info": self.get_tools_info(),
            "current_plan": self.get_current_plan(),
            "plan_status": self.get_plan_status()
        }