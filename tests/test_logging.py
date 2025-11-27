#!/usr/bin/env python3
"""
测试日志系统功能的脚本
"""

import os
import sys
import tempfile
import time

# 将当前目录添加到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from qwen3_asr_toolkit.logging_config import setup_logging, get_logger, log_exception

def test_basic_logging():
    """测试基本日志功能"""
    print("=== 测试基本日志功能 ===")
    
    # 设置日志
    logger = setup_logging(
        log_dir="./test_logs",
        log_level="DEBUG",
        log_file="test_basic.log",
        enable_console=True,
        enable_file=True,
        logger_name="test_basic"
    )
    
    # 测试不同级别的日志
    logger.debug("这是一条DEBUG级别的日志")
    logger.info("这是一条INFO级别的日志")
    logger.warning("这是一条WARNING级别的日志")
    logger.error("这是一条ERROR级别的日志")
    logger.critical("这是一条CRITICAL级别的日志")
    
    print("基本日志功能测试完成\n")

def test_exception_logging():
    """测试异常日志功能"""
    print("=== 测试异常日志功能 ===")
    
    logger = get_logger("test_exception")
    
    try:
        # 故意制造一个异常
        result = 1 / 0
    except Exception as e:
        log_exception(logger, e, "测试异常捕获")
    
    print("异常日志功能测试完成\n")

def test_multiple_loggers():
    """测试多个日志记录器"""
    print("=== 测试多个日志记录器 ===")
    
    # 创建不同的日志记录器
    logger1 = setup_logging(
        log_dir="./test_logs",
        log_level="INFO",
        log_file="test_module1.log",
        logger_name="module1"
    )
    
    logger2 = setup_logging(
        log_dir="./test_logs",
        log_level="DEBUG",
        log_file="test_module2.log",
        logger_name="module2"
    )
    
    logger1.info("来自模块1的信息")
    logger2.debug("来自模块2的调试信息")
    logger2.info("来自模块2的信息")
    
    print("多个日志记录器测试完成\n")

def test_file_path_creation():
    """测试日志文件路径创建"""
    print("=== 测试日志文件路径创建 ===")
    
    # 使用一个需要创建的目录
    test_log_dir = "./test_logs/subdir/deep"
    
    logger = setup_logging(
        log_dir=test_log_dir,
        log_level="INFO",
        log_file="test_path.log",
        logger_name="test_path"
    )
    
    logger.info(f"日志文件应该被创建在: {test_log_dir}")
    logger.info("如果目录不存在，应该自动创建")
    
    print("日志文件路径创建测试完成\n")

def test_existing_modules():
    """测试现有模块的日志功能"""
    print("=== 测试现有模块的日志功能 ===")
    
    # 导入现有的模块
    from qwen3_asr_toolkit.service import logger as service_logger
    from qwen3_asr_toolkit.jasr import logger as jasr_logger
    from qwen3_asr_toolkit.qwen3asr import logger as qwen3asr_logger
    from qwen3_asr_toolkit.audio_tools import logger as audio_tools_logger
    
    service_logger.info("来自service模块的日志")
    jasr_logger.info("来自jasr模块的日志")
    qwen3asr_logger.info("来自qwen3asr模块的日志")
    audio_tools_logger.info("来自audio_tools模块的日志")
    
    print("现有模块日志功能测试完成\n")

def test_log_levels():
    """测试不同日志级别"""
    print("=== 测试不同日志级别 ===")
    
    # 测试INFO级别
    info_logger = setup_logging(
        log_dir="./test_logs",
        log_level="INFO",
        log_file="test_info_level.log",
        logger_name="test_info"
    )
    
    info_logger.debug("这条DEBUG日志不应该显示")
    info_logger.info("这条INFO日志应该显示")
    info_logger.warning("这条WARNING日志应该显示")
    
    # 测试WARNING级别
    warning_logger = setup_logging(
        log_dir="./test_logs",
        log_level="WARNING",
        log_file="test_warning_level.log",
        logger_name="test_warning"
    )
    
    warning_logger.debug("这条DEBUG日志不应该显示")
    warning_logger.info("这条INFO日志不应该显示")
    warning_logger.warning("这条WARNING日志应该显示")
    warning_logger.error("这条ERROR日志应该显示")
    
    print("不同日志级别测试完成\n")

def main():
    """主测试函数"""
    print("开始测试Qwen3 ASR日志系统...")
    print("=" * 50)
    
    # 运行所有测试
    test_basic_logging()
    test_exception_logging()
    test_multiple_loggers()
    test_file_path_creation()
    test_existing_modules()
    test_log_levels()
    
    print("=" * 50)
    print("所有日志系统测试完成！")
    print("请检查 ./test_logs 目录中的日志文件")
    
    # 列出创建的日志文件
    if os.path.exists("./test_logs"):
        print("\n创建的日志文件:")
        for root, dirs, files in os.walk("./test_logs"):
            for file in files:
                if file.endswith('.log'):
                    file_path = os.path.join(root, file)
                    print(f"  - {file_path}")

if __name__ == "__main__":
    main()