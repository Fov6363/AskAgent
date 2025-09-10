"""Tool基础类定义"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json


class BaseTool(ABC):
    """Tool基类，定义标准接口"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """工具名称，用于LLM调用时识别"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """工具描述，帮助LLM理解何时使用此工具"""
        pass
    
    @property
    @abstractmethod
    def parameters(self) -> Dict[str, Any]:
        """参数Schema，JSON Schema格式，用于LLM了解如何传参"""
        pass
    
    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        执行工具功能
        
        Returns:
            Dict with keys:
                - success: bool, 是否成功执行
                - data: Any, 返回的数据
                - message: str, 执行结果描述
        """
        pass
    
    def to_openai_function(self) -> Dict[str, Any]:
        """转换为OpenAI Function Calling格式"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }
    
    def validate_parameters(self, **kwargs) -> bool:
        """验证输入参数是否符合schema要求"""
        try:
            required_params = self.parameters.get("required", [])
            for param in required_params:
                if param not in kwargs:
                    return False
            return True
        except Exception:
            return False
    
    def safe_execute(self, **kwargs) -> Dict[str, Any]:
        """安全执行，包含参数验证和异常处理"""
        try:
            if not self.validate_parameters(**kwargs):
                return {
                    "success": False,
                    "data": None,
                    "message": "参数验证失败"
                }
            
            return self.execute(**kwargs)
            
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "message": f"工具执行失败: {str(e)}"
            }