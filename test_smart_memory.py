#!/usr/bin/env python3
"""
SmartMemory功能测试脚本

这个脚本演示SmartMemory的智能压缩功能，无需真实的API调用。
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent.memory import SmartMemory, Message
from datetime import datetime
import time

class MockLLMClient:
    """模拟LLM客户端用于测试"""
    
    def chat_completion(self, messages, max_tokens=300, temperature=0.3):
        # 模拟总结功能
        conversation_content = ""
        for msg in messages:
            if msg["role"] == "user":
                conversation_content += f"用户询问了关于{msg['content'][:20]}...的问题; "
        
        summary = f"总结: 用户在这段对话中{conversation_content}助手提供了相应的回答和建议。"
        
        # 模拟API延迟
        time.sleep(0.1)
        return summary

def test_smart_memory():
    """测试SmartMemory功能"""
    
    print("🧠 SmartMemory 功能测试")
    print("=" * 50)
    
    # 创建SmartMemory实例
    memory = SmartMemory(max_messages=10, compress_threshold=8, compress_to=4)
    mock_llm = MockLLMClient()
    memory.set_llm_client(mock_llm)
    
    print(f"初始化参数:")
    print(f"- 最大消息数: {memory.max_messages}")
    print(f"- 压缩阈值: {memory.compress_threshold}")
    print(f"- 压缩后保留: {memory.compress_to}")
    print()
    
    # 添加系统消息
    memory.add_message("system", "你是一个智能助手")
    print(f"✅ 添加系统消息，当前消息数: {memory.count()}")
    
    # 模拟对话，触发压缩
    test_conversations = [
        ("user", "什么是人工智能？"),
        ("assistant", "人工智能是指通过计算机系统模拟人类智能的技术..."),
        ("user", "机器学习和深度学习有什么区别？"),
        ("assistant", "机器学习是人工智能的一个分支，而深度学习是机器学习的一个子集..."),
        ("user", "Python在AI开发中有什么优势？"),
        ("assistant", "Python在AI开发中具有语法简洁、库丰富等优势..."),
        ("user", "如何开始学习机器学习？"),
        ("assistant", "建议从数学基础开始，然后学习Python编程..."),
        ("user", "推荐一些机器学习的书籍"),
        ("assistant", "推荐《机器学习实战》、《统计学习方法》等书籍..."),
        ("user", "TensorFlow和PyTorch哪个更适合初学者？"),
        ("assistant", "对于初学者，PyTorch的API更直观，更容易理解..."),
    ]
    
    print("🔄 开始添加对话消息...\n")
    
    for i, (role, content) in enumerate(test_conversations, 1):
        print(f"第{i}轮对话:")
        print(f"  {role}: {content[:50]}...")
        
        memory.add_message(role, content)
        
        info = memory.get_compression_info()
        print(f"  📊 消息数: {info['current_message_count']}, 压缩次数: {info['compression_count']}")
        
        # 检查是否发生了压缩
        if info['compression_count'] > 0 and i > 4:
            print(f"  🎯 检测到记忆压缩！")
            # 显示当前消息内容
            messages = memory.get_messages_for_api()
            for msg in messages:
                if "[对话总结" in msg["content"]:
                    print(f"  📝 {msg['content'][:100]}...")
        
        print()
        
        if i % 4 == 0:
            print("-" * 30)
    
    # 最终统计
    final_info = memory.get_compression_info()
    print("🎉 测试完成！")
    print(f"最终统计:")
    print(f"- 总压缩次数: {final_info['compression_count']}")
    print(f"- 最终消息数: {final_info['current_message_count']}")
    print(f"- 原始消息数: {len(test_conversations) + 1}")  # +1 for system message
    
    print("\n📋 当前记忆内容:")
    messages = memory.get_messages_for_api()
    for i, msg in enumerate(messages, 1):
        content_preview = msg["content"][:80] + "..." if len(msg["content"]) > 80 else msg["content"]
        print(f"{i}. [{msg['role']}] {content_preview}")

if __name__ == "__main__":
    test_smart_memory()