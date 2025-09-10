"""LLM API调用模块"""
import openai
from typing import List, Dict, Optional, Any
import time
import streamlit as st
import json
from utils.logger import get_logger


class LLMClient:
    def __init__(self, api_key: str, model: str = "deepseek-chat", base_url: str = "https://api.deepseek.com/v1"):
        self.client = openai.OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.base_url = base_url
        self.logger = get_logger("LLMClient")
    
    def chat_completion(self, 
                       messages: List[Dict[str, str]], 
                       max_tokens: int = 1000, 
                       temperature: float = 0.7,
                       tools: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """
        调用LLM API进行对话
        
        Args:
            messages: 对话消息列表
            max_tokens: 最大token数
            temperature: 生成温度
            tools: 可用工具列表，用于Function Calling
            
        Returns:
            Dict包含: content (str), tool_calls (List[Dict]), usage_info (Dict)
        """
        # 记录调用开始时间
        start_time = time.time()
        
        try:
            # 构建API调用参数
            api_params = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature
            }
            
            # 如果提供了tools，添加到参数中
            if tools:
                api_params["tools"] = tools
                api_params["tool_choice"] = "auto"  # 让模型自动决定是否调用工具
            
            # 记录调用前日志
            self.logger.logger.debug(f"开始LLM API调用 - 模型: {self.model}")
            
            response = self.client.chat.completions.create(**api_params)
            
            # 计算耗时
            duration = time.time() - start_time
            
            message = response.choices[0].message
            
            # 构建返回结果
            result = {
                "content": message.content or "",
                "tool_calls": [],
                "usage_info": {
                    "prompt_tokens": getattr(response.usage, 'prompt_tokens', 0),
                    "completion_tokens": getattr(response.usage, 'completion_tokens', 0),
                    "total_tokens": getattr(response.usage, 'total_tokens', 0)
                } if hasattr(response, 'usage') and response.usage else {}
            }
            
            # 处理工具调用
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    result["tool_calls"].append({
                        "id": tool_call.id,
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments
                    })
            
            # 记录详细的调用日志
            self.logger.log_llm_call(
                messages=messages,
                response=result,
                tools=tools,
                model=self.model,
                duration=duration
            )
            
            return result
        
        except openai.RateLimitError as e:
            duration = time.time() - start_time
            error_msg = "API调用频率限制，请稍后重试"
            self.logger.logger.error(f"RateLimitError after {duration:.2f}s: {str(e)}")
            st.error(error_msg)
            return {
                "content": "抱歉，请求过于频繁，请稍后再试。",
                "tool_calls": [],
                "usage_info": {}
            }
        
        except openai.AuthenticationError as e:
            duration = time.time() - start_time
            error_msg = "API密钥无效，请检查配置"
            self.logger.logger.error(f"AuthenticationError after {duration:.2f}s: {str(e)}")
            st.error(error_msg)
            return {
                "content": "API密钥验证失败，请检查配置。",
                "tool_calls": [],
                "usage_info": {}
            }
        
        except Exception as e:
            duration = time.time() - start_time
            error_msg = f"API调用出错: {str(e)}"
            self.logger.logger.error(f"API调用异常 after {duration:.2f}s: {str(e)}")
            st.error(error_msg)
            return {
                "content": f"抱歉，出现了错误: {str(e)}",
                "tool_calls": [],
                "usage_info": {}
            }
    
    def simple_chat_completion(self, 
                              messages: List[Dict[str, str]], 
                              max_tokens: int = 1000, 
                              temperature: float = 0.7) -> str:
        """简单的对话调用，返回文本内容（兼容原有代码）"""
        result = self.chat_completion(messages, max_tokens, temperature)
        return result["content"]
    
    def test_connection(self) -> bool:
        """测试API连接"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            return True
        except Exception:
            return False