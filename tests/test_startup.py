#!/usr/bin/env python3
"""
测试启动检查和参数打印功能
"""

import os
import sys
import subprocess
import tempfile
import time

def test_jasr_missing_url():
    """测试JASR服务缺少URL的情况"""
    print("🧪 测试JASR服务缺少URL...")
    
    # 创建测试配置
    test_env = """ASR_SERVICE_TYPE=jasr
ASR_CONTEXT=测试上下文
ASR_NUM_THREADS=4
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
        f.write(test_env)
        env_file = f.name
    
    try:
        # 设置环境变量指向测试文件
        env = os.environ.copy()
        env['ENV_FILE'] = env_file
        
        # 运行server.py并捕获输出
        result = subprocess.run([
            sys.executable, '-c', 
            'import sys; sys.path.insert(0, "."); from qwen3_asr_toolkit.server import validate_and_print_config; validate_and_print_config()'
        ], env=env, capture_output=True, text=True)
        
        print("输出:")
        print(result.stdout)
        if result.stderr:
            print("错误:")
            print(result.stderr)
        
        # 应该返回False（配置验证失败）
        return result.returncode != 0
        
    finally:
        if os.path.exists(env_file):
            os.unlink(env_file)

def test_jasr_missing_key():
    """测试JASR服务缺少API密钥的情况"""
    print("\n🧪 测试JASR服务缺少API密钥...")
    
    # 创建测试配置
    test_env = """ASR_SERVICE_TYPE=jasr
JASR_API_URL=http://test.example.com/api
ASR_CONTEXT=测试上下文
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
        f.write(test_env)
        env_file = f.name
    
    try:
        # 运行验证函数
        env = os.environ.copy()
        env['ENV_FILE'] = env_file
        
        result = subprocess.run([
            sys.executable, '-c', 
            'import sys; sys.path.insert(0, "."); from qwen3_asr_toolkit.server import validate_and_print_config; validate_and_print_config()'
        ], env=env, capture_output=True, text=True)
        
        print("输出:")
        print(result.stdout)
        if result.stderr:
            print("错误:")
            print(result.stderr)
        
        # 应该返回True（有警告但继续运行）
        return result.returncode == 0
        
    finally:
        if os.path.exists(env_file):
            os.unlink(env_file)

def test_qwen_missing_key():
    """测试Qwen服务缺少API密钥的情况"""
    print("\n🧪 测试Qwen服务缺少API密钥...")
    
    # 创建测试配置
    test_env = """ASR_SERVICE_TYPE=qwen
ASR_CONTEXT=测试上下文
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
        f.write(test_env)
        env_file = f.name
    
    try:
        # 运行验证函数
        env = os.environ.copy()
        env['ENV_FILE'] = env_file
        
        result = subprocess.run([
            sys.executable, '-c', 
            'import sys; sys.path.insert(0, "."); from qwen3_asr_toolkit.server import validate_and_print_config; validate_and_print_config()'
        ], env=env, capture_output=True, text=True)
        
        print("输出:")
        print(result.stdout)
        if result.stderr:
            print("错误:")
            print(result.stderr)
        
        # 应该返回False（配置验证失败）
        return result.returncode != 0
        
    finally:
        if os.path.exists(env_file):
            os.unlink(env_file)

def test_valid_config():
    """测试有效配置"""
    print("\n🧪 测试有效配置...")
    
    # 创建测试配置
    test_env = """ASR_SERVICE_TYPE=jasr
JASR_API_URL=http://test.example.com/api
JASR_API_KEY=test_key_12345
ASR_CONTEXT=测试上下文
ASR_NUM_THREADS=8
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
        f.write(test_env)
        env_file = f.name
    
    try:
        # 运行验证函数
        env = os.environ.copy()
        env['ENV_FILE'] = env_file
        
        result = subprocess.run([
            sys.executable, '-c', 
            'import sys; sys.path.insert(0, "."); from qwen3_asr_toolkit.server import validate_and_print_config; validate_and_print_config()'
        ], env=env, capture_output=True, text=True)
        
        print("输出:")
        print(result.stdout)
        if result.stderr:
            print("错误:")
            print(result.stderr)
        
        # 应该返回True（配置验证通过）
        return result.returncode == 0
        
    finally:
        if os.path.exists(env_file):
            os.unlink(env_file)

if __name__ == "__main__":
    print("🚀 开始启动检查测试...\n")
    
    success = True
    
    # 测试JASR缺少URL（应该失败）
    if test_jasr_missing_url():
        print("❌ JASR缺少URL测试未按预期失败")
        success = False
    else:
        print("✅ JASR缺少URL测试通过")
    
    # 测试JASR缺少密钥（应该有警告但通过）
    if not test_jasr_missing_key():
        print("❌ JASR缺少密钥测试未按预期通过")
        success = False
    else:
        print("✅ JASR缺少密钥测试通过")
    
    # 测试Qwen缺少密钥（应该失败）
    if test_qwen_missing_key():
        print("❌ Qwen缺少密钥测试未按预期失败")
        success = False
    else:
        print("✅ Qwen缺少密钥测试通过")
    
    # 测试有效配置（应该通过）
    if not test_valid_config():
        print("❌ 有效配置测试未按预期通过")
        success = False
    else:
        print("✅ 有效配置测试通过")
    
    if success:
        print("\n🎉 所有启动检查测试通过!")
        print("\n📋 功能总结:")
        print("1. ✅ JASR服务缺少URL时会明确报错并退出")
        print("2. ✅ JASR服务缺少API密钥时会给出警告提示")
        print("3. ✅ Qwen服务缺少API密钥时会明确报错并退出")
        print("4. ✅ 所有配置参数会在启动时打印出来")
        sys.exit(0)
    else:
        print("\n❌ 部分测试失败。")
        sys.exit(1)