#!/usr/bin/env python3
"""
测试 ASR API 服务的简单脚本
"""

import requests
import json
import sys
import time
import os

def test_health_check(base_url="http://localhost:8000"):
    """测试健康检查接口"""
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print(f"✅ 健康检查通过: {response.json()}")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

def test_config_api(base_url="http://localhost:8000"):
    """测试配置接口"""
    try:
        # 获取当前配置
        response = requests.get(f"{base_url}/config")
        if response.status_code == 200:
            print(f"✅ 获取配置成功")
            config = response.json()
            print(f"当前服务类型: {config.get('service_type', '未知')}")
            
            # 测试更新配置
            update_data = {
                "num_threads": 8,
                "context": "测试上下文"
            }
            response = requests.post(f"{base_url}/config", json=update_data)
            if response.status_code == 200:
                print("✅ 配置更新成功")
                return True
            else:
                print(f"❌ 配置更新失败: {response.status_code}")
                return False
        else:
            print(f"❌ 获取配置失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 配置接口异常: {e}")
        return False

def test_asr_with_url(base_url="http://localhost:8000", audio_url=None):
    """测试URL音频转录"""
    if not audio_url:
        print("⚠️  未提供音频URL，跳过URL测试")
        return True
    
    try:
        print(f"正在测试URL音频转录: {audio_url}")
        data = {
            "url": audio_url,
            "context": "测试音频转录"
        }
        
        response = requests.post(f"{base_url}/asr/url", data=data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ URL音频转录成功")
            print(f"TXT内容: {result.get('txt', '')[:100]}...")
            print(f"SRT内容: {result.get('srt', '')[:100]}...")
            return True
        else:
            print(f"❌ URL音频转录失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False
    except Exception as e:
        print(f"❌ URL音频转录异常: {e}")
        return False

def main():
    """主测试函数"""
    base_url = "http://localhost:8000"
    
    print("🚀 开始测试 ASR API 服务...")
    print(f"测试地址: {base_url}")
    print("-" * 50)
    
    # 测试1: 健康检查
    print("1. 测试健康检查接口...")
    if not test_health_check(base_url):
        print("❌ 健康检查失败，停止测试")
        sys.exit(1)
    
    # 等待服务完全启动
    time.sleep(2)
    
    # 测试2: 配置接口
    print("\n2. 测试配置接口...")
    if not test_config_api(base_url):
        print("⚠️  配置接口测试失败，但不影响核心功能")
    
    # 测试3: URL音频转录（需要有效的音频URL）
    print("\n3. 测试URL音频转录...")
    # 示例音频URL（可以根据需要修改）
    test_url = os.environ.get("TEST_AUDIO_URL", "")
    test_asr_with_url(base_url, test_url)
    
    print("\n✅ 测试完成！")
    print("📋 使用说明:")
    print("  - 文件上传: POST /asr (multipart/form-data)")
    print("  - URL处理: POST /asr/url")
    print("  - 配置管理: GET/POST /config")
    print("  - 健康检查: GET /health")
    print("\n🔧 环境变量:")
    print("  - JASR_API_URL: JASR服务地址")
    print("  - JASR_API_KEY: JASR API密钥")
    print("  - DASHSCOPE_API_KEY: DashScope API密钥")
    print("  - TEST_AUDIO_URL: 测试音频URL")

if __name__ == "__main__":
    main()