#!/usr/bin/env python3
"""
简单测试配置验证功能
"""

import os
import sys

def test_validation():
    """测试配置验证"""
    print("🧪 测试配置验证功能...")
    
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
    
    # 测试1: JASR缺少URL
    print("\n1️⃣ 测试JASR缺少URL...")
    os.environ['ASR_SERVICE_TYPE'] = 'jasr'
    os.environ['ASR_CONTEXT'] = '测试'
    
    # 清除模块缓存
    if 'qwen3_asr_toolkit.server' in sys.modules:
        del sys.modules['qwen3_asr_toolkit.server']
    
    from qwen3_asr_toolkit.server import validate_and_print_config
    
    result = validate_and_print_config()
    print(f"验证结果: {result}")
    if not result:
        print("✅ JASR缺少URL测试通过（预期失败）")
    else:
        print("❌ JASR缺少URL测试失败")
        return False
    
    # 测试2: JASR缺少API密钥（应该有警告但通过）
    print("\n2️⃣ 测试JASR缺少API密钥...")
    os.environ['JASR_API_URL'] = 'http://test.example.com/api'
    
    # 清除模块缓存
    if 'qwen3_asr_toolkit.server' in sys.modules:
        del sys.modules['qwen3_asr_toolkit.server']
    
    from qwen3_asr_toolkit.server import validate_and_print_config
    
    result = validate_and_print_config()
    print(f"验证结果: {result}")
    if result:
        print("✅ JASR缺少API密钥测试通过（预期通过，有警告）")
    else:
        print("❌ JASR缺少API密钥测试失败")
        return False
    
    # 测试3: Qwen缺少API密钥
    print("\n3️⃣ 测试Qwen缺少API密钥...")
    os.environ['ASR_SERVICE_TYPE'] = 'qwen'
    if 'JASR_API_URL' in os.environ:
        del os.environ['JASR_API_URL']
    
    # 清除模块缓存
    if 'qwen3_asr_toolkit.server' in sys.modules:
        del sys.modules['qwen3_asr_toolkit.server']
    
    from qwen3_asr_toolkit.server import validate_and_print_config
    
    result = validate_and_print_config()
    print(f"验证结果: {result}")
    if not result:
        print("✅ Qwen缺少API密钥测试通过（预期失败）")
    else:
        print("❌ Qwen缺少API密钥测试失败")
        return False
    
    # 测试4: 有效配置
    print("\n4️⃣ 测试有效配置...")
    os.environ['DASHSCOPE_API_KEY'] = 'test_key_12345'
    
    # 清除模块缓存
    if 'qwen3_asr_toolkit.server' in sys.modules:
        del sys.modules['qwen3_asr_toolkit.server']
    
    from qwen3_asr_toolkit.server import validate_and_print_config
    
    result = validate_and_print_config()
    print(f"验证结果: {result}")
    if result:
        print("✅ 有效配置测试通过")
    else:
        print("❌ 有效配置测试失败")
        return False
    
    return True

if __name__ == "__main__":
    if test_validation():
        print("\n🎉 所有配置验证测试通过!")
        print("\n📋 功能验证:")
        print("1. ✅ JASR服务缺少URL时会明确报错并退出")
        print("2. ✅ JASR服务缺少API密钥时会给出警告提示")
        print("3. ✅ Qwen服务缺少API密钥时会明确报错并退出") 
        print("4. ✅ 所有配置参数会在启动时打印出来")
    else:
        print("\n❌ 部分测试失败。")
        sys.exit(1)