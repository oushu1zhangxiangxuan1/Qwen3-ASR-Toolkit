#!/usr/bin/env python3
"""
简化版日志系统测试脚本
"""

import os
import sys

def test_basic_logging():
    """测试基本日志功能"""
    print("=== 测试基本日志功能 ===")
    
    # 直接导入日志配置
    from qwen3_asr_toolkit.logging_config import setup_logging, get_logger, log_exception
    
    # 设置日志
    logger = setup_logging(
        log_dir="./test_logs",
        log_level="DEBUG",
        log_file="test_simple.log",
        enable_console=True,
        enable_file=True,
        logger_name="test_simple"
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
    
    from qwen3_asr_toolkit.logging_config import get_logger, log_exception
    
    logger = get_logger("test_exception")
    
    try:
        # 故意制造一个异常
        result = 1 / 0
    except Exception as e:
        log_exception(logger, e, "测试异常捕获")
    
    print("异常日志功能测试完成\n")

def test_file_creation():
    """测试日志文件创建"""
    print("=== 测试日志文件创建 ===")
    
    from qwen3_asr_toolkit.logging_config import setup_logging
    
    # 使用一个需要创建的目录
    test_log_dir = "./test_logs/deep/subdir"
    
    logger = setup_logging(
        log_dir=test_log_dir,
        log_level="INFO",
        log_file="test_creation.log",
        logger_name="test_creation"
    )
    
    logger.info(f"日志文件应该被创建在: {test_log_dir}")
    logger.info("如果目录不存在，应该自动创建")
    
    print("日志文件创建测试完成\n")

def test_log_levels():
    """测试不同日志级别"""
    print("=== 测试不同日志级别 ===")
    
    from qwen3_asr_toolkit.logging_config import setup_logging
    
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
    print("开始简化版日志系统测试...")
    print("=" * 50)
    
    try:
        # 运行基本测试
        test_basic_logging()
        test_exception_logging()
        test_file_creation()
        test_log_levels()
        
        print("=" * 50)
        print("所有简化版日志系统测试完成！")
        
        # 检查创建的日志文件
        if os.path.exists("./test_logs"):
            print("\n创建的日志文件:")
            for root, dirs, files in os.walk("./test_logs"):
                for file in files:
                    if file.endswith('.log'):
                        file_path = os.path.join(root, file)
                        print(f"  - {file_path}")
                        
            # 显示其中一个日志文件的内容
            log_files = []
            for root, dirs, files in os.walk("./test_logs"):
                for file in files:
                    if file.endswith('.log'):
                        log_files.append(os.path.join(root, file))
            
            if log_files:
                print(f"\n查看第一个日志文件内容 ({log_files[0]}):")
                try:
                    with open(log_files[0], 'r', encoding='utf-8') as f:
                        lines = f.readlines()[:10]  # 显示前10行
                        for line in lines:
                            print(f"  {line.strip()}")
                except Exception as e:
                    print(f"  无法读取日志文件: {e}")
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()