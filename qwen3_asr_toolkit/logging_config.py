import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

# 默认日志配置
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DEFAULT_LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def get_default_log_dir():
    """
    获取默认日志目录路径 - 设置为启动文件父路径下的logs目录
    """
    try:
        # 获取当前模块的文件路径
        current_file = os.path.abspath(__file__)
        # 获取父目录路径
        parent_dir = os.path.dirname(os.path.dirname(current_file))
        # 在父目录下创建logs文件夹
        log_dir = os.path.join(parent_dir, "logs")
        return log_dir
    except Exception:
        # 如果出错，回退到用户主目录下的asr-logs
        return os.path.join(os.path.expanduser("~"), "asr-logs")


DEFAULT_LOG_DIR = get_default_log_dir()

# 日志级别映射
LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}


def setup_logging(
    log_dir: Optional[str] = None,
    log_level: str = DEFAULT_LOG_LEVEL,
    log_file: Optional[str] = None,
    enable_console: bool = True,
    enable_file: bool = True,
    logger_name: Optional[str] = None
) -> logging.Logger:
    """
    设置日志配置
    
    Args:
        log_dir: 日志文件目录路径
        log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件名，如果为None则使用默认格式
        enable_console: 是否启用控制台日志
        enable_file: 是否启用文件日志
        logger_name: 日志记录器名称，如果为None则使用根记录器
    
    Returns:
        logging.Logger: 配置好的日志记录器
    """
    
    # 确定日志目录
    if log_dir is None:
        log_dir = os.getenv("LOG_DIR", DEFAULT_LOG_DIR)
    
    # 确保日志目录存在
    if enable_file:
        try:
            Path(log_dir).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"警告: 无法创建日志目录 {log_dir}: {e}")
            print("将禁用文件日志记录")
            enable_file = False
    
    # 确定日志级别
    level = LOG_LEVELS.get(log_level.upper(), logging.INFO)
    if log_level.upper() not in LOG_LEVELS:
        print(f"警告: 无效的日志级别 '{log_level}'，使用默认级别 INFO")
    
    # 确定日志文件名
    if log_file is None:
        timestamp = datetime.now().strftime("%Y%m%d")
        log_file = f"asr_{timestamp}.log"
    
    log_path = os.path.join(log_dir, log_file)
    
    # 创建日志记录器
    if logger_name:
        logger = logging.getLogger(logger_name)
    else:
        logger = logging.getLogger()
    
    # 清除现有的处理器
    logger.handlers.clear()
    
    # 设置日志级别
    logger.setLevel(level)
    
    # 创建格式化器
    formatter = logging.Formatter(
        fmt=DEFAULT_LOG_FORMAT,
        datefmt=DEFAULT_LOG_DATE_FORMAT
    )
    
    # 控制台处理器
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # 文件处理器
    if enable_file:
        try:
            file_handler = logging.FileHandler(log_path, encoding='utf-8')
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            print(f"警告: 无法创建日志文件 {log_path}: {e}")
            print("将禁用文件日志记录")
    
    # 记录日志系统启动信息
    if enable_file:
        logger.info(f"日志系统已启动，日志文件: {log_path}")
        logger.info(f"日志级别: {log_level.upper()}")
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的日志记录器
    
    Args:
        name: 日志记录器名称
    
    Returns:
        logging.Logger: 日志记录器
    """
    return logging.getLogger(name)


def log_exception(logger: logging.Logger, exception: Exception, message: str = ""):
    """
    记录异常信息，包括完整的traceback
    
    Args:
        logger: 日志记录器
        exception: 异常对象
        message: 额外的消息
    """
    import traceback
    
    if message:
        logger.error(f"{message}: {str(exception)}")
    else:
        logger.error(f"发生异常: {str(exception)}")
    
    # 记录完整的traceback
    logger.error("异常详细信息:")
    for line in traceback.format_exception(type(exception), exception, exception.__traceback__):
        for sub_line in line.strip().split('\n'):
            if sub_line:
                logger.error(f"  {sub_line}")


# 模块初始化时设置默认日志
def init_default_logging():
    """初始化默认日志配置"""
    # 从环境变量读取配置
    log_dir = os.getenv("LOG_DIR")
    log_level = os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL)
    
    # 如果环境变量中没有配置，使用默认配置
    if not log_dir and not os.getenv("LOG_LEVEL"):
        # 检查是否在测试环境中
        if 'pytest' in sys.modules:
            # 测试环境中使用控制台日志
            setup_logging(enable_file=False, log_level="DEBUG")
        else:
            # 生产环境中使用完整日志配置
            setup_logging(log_level=log_level)
    else:
        # 根据环境变量配置日志
        setup_logging(
            log_dir=log_dir,
            log_level=log_level
        )


# 模块导入时自动初始化
if __name__ != "__main__":
    init_default_logging()