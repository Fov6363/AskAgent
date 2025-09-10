"""日期时间工具"""
from datetime import datetime, timezone
from typing import Dict, Any
from tools.base import BaseTool


class DateTimeTool(BaseTool):
    """获取当前日期时间信息的工具"""
    
    @property
    def name(self) -> str:
        return "get_datetime"
    
    @property
    def description(self) -> str:
        return """获取当前的日期和时间信息。当用户询问现在的时间、今天是哪一天、现在几点等时间相关问题时使用此工具。
        可以获取：今天日期、现在时间、星期几、年月日等信息。"""
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "format": {
                    "type": "string",
                    "description": "返回的时间格式类型",
                    "enum": ["full", "date", "time", "chinese", "iso"],
                    "default": "full"
                },
                "timezone": {
                    "type": "string", 
                    "description": "时区，默认为本地时区",
                    "default": "local"
                }
            },
            "required": []
        }
    
    def execute(self, format: str = "full", timezone_str: str = "local", **kwargs) -> Dict[str, Any]:
        """
        执行获取日期时间
        
        Args:
            format: 格式类型 (full/date/time/chinese/iso)
            timezone_str: 时区设置
            
        Returns:
            包含日期时间信息的字典
        """
        try:
            now = datetime.now()
            
            # 准备多种格式的时间信息
            time_info = {
                "timestamp": now.timestamp(),
                "year": now.year,
                "month": now.month, 
                "day": now.day,
                "hour": now.hour,
                "minute": now.minute,
                "second": now.second,
                "weekday": now.weekday(),  # 0=Monday
                "weekday_name": now.strftime("%A"),
                "month_name": now.strftime("%B")
            }
            
            # 根据format返回不同格式
            if format == "date":
                result = now.strftime("%Y-%m-%d")
                message = f"今天是 {result}"
                
            elif format == "time":
                result = now.strftime("%H:%M:%S")
                message = f"现在时间是 {result}"
                
            elif format == "chinese":
                weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
                weekday_cn = weekdays[now.weekday()]
                result = f"{now.year}年{now.month}月{now.day}日 {weekday_cn} {now.strftime('%H:%M:%S')}"
                message = f"现在是 {result}"
                
            elif format == "iso":
                result = now.isoformat()
                message = f"ISO格式时间：{result}"
                
            else:  # full
                weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
                weekday_cn = weekdays[now.weekday()]
                date_str = f"{now.year}年{now.month}月{now.day}日"
                time_str = now.strftime("%H:%M:%S")
                
                result = {
                    "date": now.strftime("%Y-%m-%d"),
                    "time": time_str,
                    "chinese_date": date_str,
                    "weekday": weekday_cn,
                    "full_datetime": f"{date_str} {weekday_cn} {time_str}",
                    "details": time_info
                }
                message = f"现在是 {date_str} {weekday_cn} {time_str}"
            
            return {
                "success": True,
                "data": result,
                "message": message
            }
            
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "message": f"获取时间失败: {str(e)}"
            }


class CalculatorTool(BaseTool):
    """简单计算器工具"""
    
    @property
    def name(self) -> str:
        return "calculate"
    
    @property
    def description(self) -> str:
        return """执行基本的数学计算，支持加减乘除、乘方等运算。
        当用户提出数学计算问题时使用，如：1+1、10*5、2的3次方等。"""
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "要计算的数学表达式，如：'2+3*4'、'10/2'、'2**3'等"
                }
            },
            "required": ["expression"]
        }
    
    def execute(self, expression: str, **kwargs) -> Dict[str, Any]:
        """执行数学计算"""
        try:
            # 安全的数学表达式计算
            # 只允许基本数学运算和函数
            allowed_names = {
                k: v for k, v in __builtins__.items() 
                if k in ('abs', 'round', 'min', 'max', 'pow')
            }
            allowed_names.update({
                'sin': __import__('math').sin,
                'cos': __import__('math').cos, 
                'tan': __import__('math').tan,
                'sqrt': __import__('math').sqrt,
                'log': __import__('math').log,
                'pi': __import__('math').pi,
                'e': __import__('math').e
            })
            
            # 计算表达式
            result = eval(expression, {"__builtins__": {}}, allowed_names)
            
            return {
                "success": True,
                "data": result,
                "message": f"{expression} = {result}"
            }
            
        except ZeroDivisionError:
            return {
                "success": False,
                "data": None,
                "message": "除零错误：不能除以零"
            }
        except (SyntaxError, NameError, TypeError) as e:
            return {
                "success": False,
                "data": None, 
                "message": f"表达式错误：{str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "message": f"计算失败：{str(e)}"
            }