#!/usr/bin/env python3
"""
测试server.py中的配置加载
"""

import os
import sys

def test_server_config():
    """测试server配置加载"""
    print("🧪 测试server配置加载...")
    
    # 清除已导入的模块，确保重新加载
    modules_to_clear = [mod for mod in sys.modules.keys() if mod.startswith('qwen3_asr_toolkit')]
    for mod in modules_to_clear:
        del sys.modules[mod]
    
    # 导入server模块
    sys.path.insert(0, '.')
    from qwen3_asr_toolkit.server import service_config
    
    print("✅ Server配置加载成功!")
    print(f"上下文: {service_config['context']}")
    print(f"线程数: {service_config['num_threads']}")
    print(f"服务类型: {service_config['service_type']}")
    print(f"DashScope密钥: {service_config['dashscope_api_key']}")
    print(f"JASR API地址: {service_config['jasr_api_url']}")
    print(f"JASR密钥: {service_config['jasr_api_key']}")
    
    # 验证配置值
    expected_context = '测试上下文内容'
    expected_threads = 8
    expected_service_type = 'qwen'
    expected_dashscope_key = 'test_dashscope_key_123'
    expected_jasr_url = 'http://test.example.com:8080/api'
    expected_jasr_key = 'test_jasr_key_456'
    
    if (service_config['context'] == expected_context and
        service_config['num_threads'] == expected_threads and
        service_config['service_type'] == expected_service_type and
        service_config['dashscope_api_key'] == expected_dashscope_key and
        service_config['jasr_api_url'] == expected_jasr_url and
        service_config['jasr_api_key'] == expected_jasr_key):
        print("✅ 所有配置项验证通过!")
        return True
    else:
        print("❌ 配置验证失败!")
        print(f"期望上下文: {expected_context}, 实际: {service_config['context']}")
        print(f"期望线程数: {expected_threads}, 实际: {service_config['num_threads']}")
        print(f"期望服务类型: {expected_service_type}, 实际: {service_config['service_type']}")
        print(f"期望DashScope密钥: {expected_dashscope_key}, 实际: {service_config['dashscope_api_key']}")
        print(f"期望JASR URL: {expected_jasr_url}, 实际: {service_config['jasr_api_url']}")
        print(f"期望JASR密钥: {expected_jasr_key}, 实际: {service_config['jasr_api_key']}")
        return False

if __name__ == "__main__":
    if test_server_config():
        print("\n🎉 Server配置加载功能正常!")
    else:
        print("\n❌ Server配置加载功能有问题。")
        sys.exit(1)