"""LLM API调用模块"""
import openai
from typing import List, Dict
import time
import streamlit as st


class LLMClient:
    def __init__(self, api_key: str, model: str = "deepseek-chat", base_url: str = "https://api.deepseek.com/v1"):
        self.client = openai.OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.base_url = base_url
    
    def chat_completion(self, 
                       messages: List[Dict[str, str]], 
                       max_tokens: int = 1000, 
                       temperature: float = 0.7) -> str:
        """调用LLM API进行对话"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )
            return response.choices[0].message.content
        
        except openai.RateLimitError:
            st.error("API调用频率限制，请稍后重试")
            return "抱歉，请求过于频繁，请稍后再试。"
        
        except openai.AuthenticationError:
            st.error("API密钥无效，请检查配置")
            return "API密钥验证失败，请检查配置。"
        
        except Exception as e:
            st.error(f"API调用出错: {str(e)}")
            return f"抱歉，出现了错误: {str(e)}"
    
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