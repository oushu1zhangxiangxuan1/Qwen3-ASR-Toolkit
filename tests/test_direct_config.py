#!/usr/bin/env python3
"""
直接测试配置文件加载
"""

import os
from dotenv import load_dotenv

def test_dotenv_loading():
    """测试dotenv加载"""
    print("🧪 测试dotenv加载...")
    
    # 清除环境变量
    env_vars = [
        'ASR_CONTEXT', 'DASHSCOPE_API_KEY', 'ASR_NUM_THREADS',
        'ASR_VAD_SEGMENT_THRESHOLD', 'ASR_TMP_DIR', 'ASR_SAVE_SRT',
        'ASR_SILENCE', 'ASR_SERVICE_TYPE', 'JASR_API_URL',
        'JASR_API_KEY', 'JASR_SYSTEM_PROMPT'
    ]
    for var in env_vars:
        if var in os.environ:
            del os.environ[var]
    
    # 加载.env文件
    load_dotenv()
    
    print("环境变量状态:")
    for var in env_vars:
        value = os.getenv(var)
        print(f"{var}: {value}")
    
    # 检查关键变量
    context = os.getenv("ASR_CONTEXT")
    num_threads = os.getenv("ASR_NUM_THREADS")
    service_type = os.getenv("ASR_SERVICE_TYPE")
    
    print(f"\n关键配置:")
    print(f"ASR_CONTEXT: {context}")
    print(f"ASR_NUM_THREADS: {num_threads}")
    print(f"ASR_SERVICE_TYPE: {service_type}")
    
    return context is not None

if __name__ == "__main__":
    if test_dotenv_loading():
        print("\n✅ dotenv加载成功!")
    else:
        print("\n❌ dotenv加载失败。")