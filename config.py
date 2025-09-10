"""配置文件"""
import os
from dotenv import load_dotenv

load_dotenv()

# API提供商配置
API_PROVIDERS = {
    "OpenAI": {
        "base_url": "https://api.openai.com/v1",
        "models": ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo-preview"],
        "api_key_env": "OPENAI_API_KEY"
    },
    "DeepSeek": {
        "base_url": "https://api.deepseek.com/v1", 
        "models": ["deepseek-chat", "deepseek-coder"],
        "api_key_env": "DEEPSEEK_API_KEY"
    }
}

# 默认配置
DEFAULT_PROVIDER = "DeepSeek"
DEFAULT_MODEL = "deepseek-chat"
DEFAULT_MAX_TOKENS = 1000
DEFAULT_TEMPERATURE = 0.7

# Memory配置
MEMORY_MAX_MESSAGES = 20      # 最大消息数量
MEMORY_COMPRESS_THRESHOLD = 15 # 触发压缩的阈值
MEMORY_COMPRESS_TO = 8        # 压缩后保留的消息数量

# 日志配置
import logging
LOG_LEVEL = logging.INFO      # 日志级别：DEBUG, INFO, WARNING, ERROR
LOG_TO_FILE = True           # 是否记录到文件
LOG_TO_CONSOLE = True        # 是否输出到控制台
LOG_FILE_MAX_SIZE = 10 * 1024 * 1024  # 日志文件最大大小 (10MB)
LOG_FILE_BACKUP_COUNT = 5    # 日志文件备份数量

# 从环境变量获取API密钥
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# 应用配置
APP_TITLE = "问答Agent"
APP_DESCRIPTION = "基于大语言模型的智能问答助手，支持OpenAI和DeepSeek"