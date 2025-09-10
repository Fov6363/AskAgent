"""Tool管理器"""
from typing import Dict, List, Any, Optional
import json
from tools.base import BaseTool
from tools.datetime_tool import DateTimeTool, CalculatorTool


class ToolManager:
    """工具管理器，负责注册和调用各种工具"""
    
    def __init__(self):
        self.tools: Dict[str, BaseTool] = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """注册默认工具"""
        default_tools = [
            DateTimeTool(),
            CalculatorTool()
        ]
        
        for tool in default_tools:
            self.register_tool(tool)
    
    def register_tool(self, tool: BaseTool):
        """注册一个工具"""
        self.tools[tool.name] = tool
    
    def unregister_tool(self, tool_name: str) -> bool:
        """注销一个工具"""
        if tool_name in self.tools:
            del self.tools[tool_name]
            return True
        return False
    
    def get_tool(self, tool_name: str) -> Optional[BaseTool]:
        """获取指定工具"""
        return self.tools.get(tool_name)
    
    def get_available_tools(self) -> List[str]:
        """获取所有可用工具名称"""
        return list(self.tools.keys())
    
    def get_tools_for_llm(self) -> List[Dict[str, Any]]:
        """获取适用于LLM Function Calling的工具定义"""
        return [tool.to_openai_function() for tool in self.tools.values()]
    
    def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """执行指定工具"""
        tool = self.get_tool(tool_name)
        if not tool:
            return {
                "success": False,
                "data": None,
                "message": f"工具 '{tool_name}' 不存在"
            }
        
        return tool.safe_execute(**kwargs)
    
    def get_tool_info(self) -> Dict[str, Any]:
        """获取所有工具的信息摘要"""
        info = {}
        for name, tool in self.tools.items():
            info[name] = {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            }
        return info
    
    def has_tool(self, tool_name: str) -> bool:
        """检查是否存在指定工具"""
        return tool_name in self.tools
    
    def get_tools_summary(self) -> str:
        """获取工具列表的文字摘要，用于向LLM说明可用工具"""
        if not self.tools:
            return "当前没有可用的工具。"
        
        summary = "可用工具列表：\n"
        for tool in self.tools.values():
            summary += f"- {tool.name}: {tool.description}\n"
        
        return summary.strip()
    
    def parse_function_call(self, function_call: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析LLM返回的function call并执行
        
        Args:
            function_call: LLM返回的函数调用信息
                例如: {
                    "name": "get_datetime",
                    "arguments": '{"format": "chinese"}'
                }
        
        Returns:
            工具执行结果
        """
        try:
            tool_name = function_call.get("name")
            arguments_str = function_call.get("arguments", "{}")
            
            if not tool_name:
                return {
                    "success": False,
                    "data": None,
                    "message": "缺少工具名称"
                }
            
            # 解析参数
            try:
                arguments = json.loads(arguments_str) if arguments_str else {}
            except json.JSONDecodeError:
                return {
                    "success": False,
                    "data": None,
                    "message": f"参数解析失败: {arguments_str}"
                }
            
            # 执行工具
            result = self.execute_tool(tool_name, **arguments)
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "message": f"函数调用处理失败: {str(e)}"
            }