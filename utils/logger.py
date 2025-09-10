"""日志配置模块"""
import logging
import os
import sys
from datetime import datetime
from typing import Optional
import json


class AgentLogger:
    """Agent专用日志器"""
    
    def __init__(self, name: str = "AskAgent", level: int = logging.INFO, 
                 log_to_file: bool = True, log_to_console: bool = True):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # 清除已有的处理器（避免重复）
        self.logger.handlers.clear()
        
        # 设置格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台输出
        if log_to_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
        
        # 文件输出
        if log_to_file:
            # 创建logs目录
            log_dir = "logs"
            if not os.path.exists(log_dir):
                os.makedirs(log_dir)
            
            # 使用时间戳创建日志文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = os.path.join(log_dir, f"agent_{timestamp}.log")
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
            
            # 同时创建一个最新的日志文件链接
            latest_log = os.path.join(log_dir, "latest.log")
            if os.path.exists(latest_log):
                os.remove(latest_log)
            
            # 创建符号链接或复制（Windows兼容性）
            try:
                os.symlink(os.path.abspath(log_file), latest_log)
            except (OSError, NotImplementedError):
                # Windows可能不支持符号链接，直接使用固定文件名
                latest_handler = logging.FileHandler(latest_log, encoding='utf-8')
                latest_handler.setFormatter(formatter)
                self.logger.addHandler(latest_handler)
    
    def log_llm_call(self, messages: list, response: dict, tools: Optional[list] = None, 
                     model: str = "", duration: float = 0.0):
        """记录LLM调用详情"""
        self.logger.info("="*80)
        self.logger.info("🤖 LLM调用开始")
        self.logger.info(f"模型: {model}")
        self.logger.info(f"耗时: {duration:.2f}秒")
        
        if tools:
            self.logger.info(f"可用工具数量: {len(tools)}")
            tool_names = [tool['function']['name'] for tool in tools if 'function' in tool]
            self.logger.info(f"工具列表: {', '.join(tool_names)}")
        
        self.logger.info("📝 输入消息:")
        for i, msg in enumerate(messages, 1):
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')
            
            # 限制内容长度，避免日志过长
            if len(content) > 500:
                content = content[:500] + "...(truncated)"
            
            self.logger.info(f"  [{i}] {role}: {content}")
            
            # 如果是工具调用消息，记录工具信息
            if 'tool_calls' in msg:
                for tool_call in msg['tool_calls']:
                    self.logger.info(f"      🔧 工具调用: {tool_call.get('function', {}).get('name', 'unknown')}")
                    
        self.logger.info("📤 LLM响应:")
        content = response.get('content', '')
        if len(content) > 1000:
            content = content[:1000] + "...(truncated)"
        self.logger.info(f"  内容: {content}")
        
        # 记录工具调用
        tool_calls = response.get('tool_calls', [])
        if tool_calls:
            self.logger.info(f"  🔧 触发工具调用数量: {len(tool_calls)}")
            for i, call in enumerate(tool_calls, 1):
                self.logger.info(f"    [{i}] {call.get('name', 'unknown')} - {call.get('arguments', '')}")
        
        # 记录token使用情况
        usage = response.get('usage_info', {})
        if usage:
            self.logger.info(f"  📊 Token使用: 输入{usage.get('prompt_tokens', 0)} + 输出{usage.get('completion_tokens', 0)} = 总计{usage.get('total_tokens', 0)}")
        
        self.logger.info("🤖 LLM调用结束")
        self.logger.info("="*80)
    
    def log_tool_call(self, tool_name: str, arguments: dict, result: dict, duration: float = 0.0):
        """记录工具调用详情"""
        self.logger.info("-"*60)
        self.logger.info(f"🔧 工具调用: {tool_name}")
        self.logger.info(f"⏱️ 耗时: {duration:.3f}秒")
        self.logger.info(f"📥 输入参数: {json.dumps(arguments, ensure_ascii=False, indent=2)}")
        
        success = result.get('success', False)
        status = "✅ 成功" if success else "❌ 失败"
        self.logger.info(f"📊 执行状态: {status}")
        self.logger.info(f"💬 返回消息: {result.get('message', 'No message')}")
        
        if success and result.get('data'):
            data = result['data']
            if isinstance(data, (dict, list)):
                data_str = json.dumps(data, ensure_ascii=False, indent=2)
                if len(data_str) > 300:
                    data_str = data_str[:300] + "...(truncated)"
                self.logger.info(f"📋 返回数据: {data_str}")
            else:
                data_str = str(data)
                if len(data_str) > 200:
                    data_str = data_str[:200] + "...(truncated)"
                self.logger.info(f"📋 返回数据: {data_str}")
        
        self.logger.info("-"*60)
    
    def log_memory_compression(self, old_count: int, new_count: int, compression_id: int):
        """记录记忆压缩事件"""
        self.logger.info("🧠 记忆压缩事件")
        self.logger.info(f"  压缩ID: #{compression_id}")
        self.logger.info(f"  消息数量: {old_count} → {new_count}")
        self.logger.info(f"  压缩比例: {(1 - new_count/old_count)*100:.1f}%")
    
    def log_user_interaction(self, user_input: str, agent_response: str, 
                           tools_used: list = None, duration: float = 0.0):
        """记录用户交互会话"""
        self.logger.info("👤 用户交互会话")
        self.logger.info(f"⏱️ 总耗时: {duration:.2f}秒")
        
        # 限制输入长度
        if len(user_input) > 200:
            user_input = user_input[:200] + "...(truncated)"
        self.logger.info(f"📝 用户输入: {user_input}")
        
        if tools_used:
            self.logger.info(f"🔧 使用工具: {', '.join(tools_used)}")
        
        # 限制响应长度
        if len(agent_response) > 300:
            agent_response = agent_response[:300] + "...(truncated)"
        self.logger.info(f"🤖 Agent回答: {agent_response}")
        
        self.logger.info("="*40)


# 全局日志器实例
_global_logger = None

def get_logger(name: str = "AskAgent", level: int = logging.INFO, 
               log_to_file: bool = True, log_to_console: bool = True) -> AgentLogger:
    """获取全局日志器实例"""
    global _global_logger
    if _global_logger is None:
        _global_logger = AgentLogger(name, level, log_to_file, log_to_console)
    return _global_logger

def set_log_level(level: int):
    """设置日志级别"""
    logger = get_logger()
    logger.logger.setLevel(level)