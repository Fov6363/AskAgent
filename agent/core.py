"""Agent核心逻辑"""
from utils.api_client import LLMClient
from agent.memory import SmartMemory
from agent.prompts import SYSTEM_PROMPT, ERROR_MESSAGE
from typing import Optional, Dict
import config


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
        
        # 设置SmartMemory的LLM客户端用于对话总结
        self.memory.set_llm_client(self.llm_client)
        
        # 添加系统提示
        self.memory.add_message("system", SYSTEM_PROMPT)
    
    def ask(self, question: str) -> str:
        """向Agent提问
        
        Args:
            question: 用户问题
            
        Returns:
            Agent的回答
        """
        if not question.strip():
            return "请输入一个有效的问题。"
        
        # 添加用户问题到记忆
        self.memory.add_message("user", question)
        
        try:
            # 获取对话历史
            messages = self.memory.get_messages_for_api()
            
            # 调用LLM
            response = self.llm_client.chat_completion(
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # 添加助手回答到记忆
            if response:
                self.memory.add_message("assistant", response)
                return response
            else:
                return ERROR_MESSAGE
                
        except Exception as e:
            return f"处理问题时出错: {str(e)}"
    
    def clear_conversation(self):
        """清空对话历史"""
        self.memory.clear()
        # 重新添加系统提示
        self.memory.add_message("system", SYSTEM_PROMPT)
    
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