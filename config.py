"""
项目配置文件
"""
import os
from dotenv import load_dotenv

load_dotenv()

# DuckDB数据库配置
DB_PATH = os.getenv('DB_PATH', 'lof_funds.db')

# 数据源配置
DATA_SOURCE = 'akshare'  # 使用akshare作为数据源

# 日志配置
LOG_LEVEL = 'INFO'
LOG_FILE = 'logs/lof_data.log'
