"""对话记忆模块"""
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class Message:
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime


class ConversationMemory:
    def __init__(self, max_messages: int = 20):
        self.messages: List[Message] = []
        self.max_messages = max_messages
    
    def add_message(self, role: str, content: str):
        """添加消息到记忆中"""
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now()
        )
        self.messages.append(message)
        
        # 保持最大消息数量限制
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
    
    def get_messages_for_api(self) -> List[Dict[str, str]]:
        """获取适用于API调用的消息格式"""
        return [
            {"role": msg.role, "content": msg.content}
            for msg in self.messages
        ]
    
    def get_conversation_history(self) -> List[Message]:
        """获取完整对话历史"""
        return self.messages.copy()
    
    def clear(self):
        """清空对话记忆"""
        self.messages.clear()
    
    def get_recent_messages(self, count: int = 5) -> List[Message]:
        """获取最近的几条消息"""
        return self.messages[-count:] if len(self.messages) >= count else self.messages
    
    def count(self) -> int:
        """获取消息总数"""
        return len(self.messages)


class SmartMemory(ConversationMemory):
    """智能记忆类 - 支持对话压缩和总结"""
    
    def __init__(self, max_messages: int = 20, compress_threshold: int = 15, compress_to: int = 8):
        """
        初始化智能记忆
        
        Args:
            max_messages: 最大消息数量
            compress_threshold: 触发压缩的阈值
            compress_to: 压缩后保留的消息数量
        """
        super().__init__(max_messages)
        self.compress_threshold = compress_threshold
        self.compress_to = compress_to
        self.llm_client = None  # 将在Agent中设置
        self._compression_count = 0
        
    def set_llm_client(self, llm_client):
        """设置LLM客户端用于对话总结"""
        self.llm_client = llm_client
    
    def add_message(self, role: str, content: str):
        """添加消息并智能管理记忆"""
        super().add_message(role, content)
        
        # 当消息数量达到压缩阈值时进行压缩
        if len(self.messages) >= self.compress_threshold:
            self.compress_memory()
    
    def compress_memory(self):
        """压缩对话记忆"""
        if not self.llm_client:
            logger.warning("LLM client not set, falling back to simple truncation")
            self.messages = self.messages[-self.max_messages:]
            return
        
        try:
            # 计算需要压缩的消息数量
            messages_to_compress = len(self.messages) - self.compress_to
            if messages_to_compress <= 0:
                return
            
            # 分离需要压缩的消息和保留的消息
            old_messages = self.messages[:messages_to_compress]
            keep_messages = self.messages[messages_to_compress:]
            
            # 跳过系统消息进行总结
            messages_for_summary = [msg for msg in old_messages if msg.role != "system"]
            
            if not messages_for_summary:
                return
                
            # 生成对话总结
            summary = self._generate_summary(messages_for_summary)
            
            if summary:
                # 创建总结消息
                summary_message = Message(
                    role="system",
                    content=f"[对话总结 #{self._compression_count + 1}] {summary}",
                    timestamp=datetime.now()
                )
                
                # 重构消息列表：保留原始系统消息 + 总结 + 最近的消息
                system_messages = [msg for msg in old_messages if msg.role == "system"]
                self.messages = system_messages + [summary_message] + keep_messages
                
                self._compression_count += 1
                logger.info(f"Memory compressed. Summary #{self._compression_count} created. "
                          f"Messages: {len(old_messages)} -> {len(self.messages)}")
            else:
                # 总结失败，使用简单截断
                self.messages = self.messages[-self.max_messages:]
                logger.warning("Summary generation failed, used simple truncation")
                
        except Exception as e:
            logger.error(f"Memory compression failed: {str(e)}")
            # 降级到简单截断
            self.messages = self.messages[-self.max_messages:]
    
    def _generate_summary(self, messages: List[Message]) -> Optional[str]:
        """生成对话总结"""
        if not messages:
            return None
            
        # 构造用于总结的消息
        conversation_text = ""
        for msg in messages:
            role_name = "用户" if msg.role == "user" else "助手"
            conversation_text += f"{role_name}: {msg.content}\n"
        
        summary_prompt = f"""
请总结以下对话的关键内容，保留重要信息和上下文。总结应该简洁明了，不超过200字：

对话内容：
{conversation_text}

总结："""
        
        try:
            summary_messages = [
                {"role": "system", "content": "你是一个专业的对话总结助手，能够准确提取对话的关键信息。"},
                {"role": "user", "content": summary_prompt}
            ]
            
            summary = self.llm_client.simple_chat_completion(
                messages=summary_messages,
                max_tokens=300,
                temperature=0.3  # 较低温度保证总结的一致性
            )
            
            return summary.strip() if summary else None
            
        except Exception as e:
            logger.error(f"Failed to generate summary: {str(e)}")
            return None
    
    def get_compression_info(self) -> Dict:
        """获取压缩统计信息"""
        return {
            "compression_count": self._compression_count,
            "current_message_count": len(self.messages),
            "max_messages": self.max_messages,
            "compress_threshold": self.compress_threshold
        }
    
    def clear(self):
        """清空记忆并重置计数器"""
        super().clear()
        self._compression_count = 0