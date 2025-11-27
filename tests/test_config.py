#!/usr/bin/env python3
"""
测试配置文件加载功能
"""

import os
import sys
import tempfile
from pathlib import Path

def test_config_loading():
    """测试配置文件加载功能"""
    print("🧪 测试配置文件加载功能...")
    
    # 创建临时配置文件
    test_config = """
# 测试配置
ASR_CONTEXT=测试上下文
ASR_NUM_THREADS=8
ASR_VAD_SEGMENT_THRESHOLD=200
ASR_TMP_DIR=/tmp/test-asr
ASR_SAVE_SRT=false
ASR_SILENCE=false
ASR_SERVICE_TYPE=qwen
DASHSCOPE_API_KEY=test_dashscope_key
JASR_API_URL=http://test.example.com/api
JASR_API_KEY=test_jasr_key
JASR_SYSTEM_PROMPT=测试系统提示
"""
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
        f.write(test_config)
        env_file = f.name
    
    try:
        # 设置环境变量指向临时配置文件
        os.environ['ENV_FILE'] = env_file
        
        # 导入server模块（会触发配置加载）
        sys.path.insert(0, 'qwen3_asr_toolkit')
        from qwen3_asr_toolkit.server import service_config
        
        print("✅ 配置文件加载成功!")
        print(f"上下文: {service_config['context']}")
        print(f"线程数: {service_config['num_threads']}")
        print(f"VAD阈值: {service_config['vad_segment_threshold']}")
        print(f"临时目录: {service_config['tmp_dir']}")
        print(f"保存SRT: {service_config['save_srt']}")
        print(f"静默模式: {service_config['silence']}")
        print(f"服务类型: {service_config['service_type']}")
        print(f"DashScope密钥: {service_config['dashscope_api_key']}")
        print(f"JASR API地址: {service_config['jasr_api_url']}")
        print(f"JASR密钥: {service_config['jasr_api_key']}")
        print(f"系统提示: {service_config['jasr_system_prompt']}")
        
        # 验证配置值
        assert service_config['context'] == '测试上下文'
        assert service_config['num_threads'] == 8
        assert service_config['vad_segment_threshold'] == 200
        assert service_config['tmp_dir'] == '/tmp/test-asr'
        assert service_config['save_srt'] == False
        assert service_config['silence'] == False
        assert service_config['service_type'] == 'qwen'
        assert service_config['dashscope_api_key'] == 'test_dashscope_key'
        assert service_config['jasr_api_url'] == 'http://test.example.com/api'
        assert service_config['jasr_api_key'] == 'test_jasr_key'
        assert service_config['jasr_system_prompt'] == '测试系统提示'
        
        print("\n✅ 所有配置项验证通过!")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists(env_file):
            os.unlink(env_file)
        # 清理导入的模块
        if 'qwen3_asr_toolkit.server' in sys.modules:
            del sys.modules['qwen3_asr_toolkit.server']
    
    return True

def test_default_config():
    """测试默认配置"""
    print("\n🧪 测试默认配置...")
    
    try:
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
        
        # 重新导入模块
        sys.path.insert(0, 'qwen3_asr_toolkit')
        from qwen3_asr_toolkit.server import service_config
        
        print("✅ 默认配置加载成功!")
        print(f"上下文: '{service_config['context']}'")
        print(f"线程数: {service_config['num_threads']}")
        print(f"服务类型: {service_config['service_type']}")
        print(f"保存SRT: {service_config['save_srt']}")
        print(f"静默模式: {service_config['silence']}")
        
        # 验证默认配置
        assert service_config['context'] == ''
        assert service_config['num_threads'] == 4
        assert service_config['service_type'] == 'jasr'
        assert service_config['save_srt'] == True
        assert service_config['silence'] == True
        
        print("\n✅ 默认配置验证通过!")
        
    except Exception as e:
        print(f"\n❌ 默认配置测试失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 开始配置文件加载测试...\n")
    
    success = True
    
    # 测试配置文件加载
    if not test_config_loading():
        success = False
    
    # 测试默认配置
    if not test_default_config():
        success = False
    
    if success:
        print("\n🎉 所有测试通过! 配置文件加载功能正常工作。")
        sys.exit(0)
    else:
        print("\n❌ 部分测试失败。")
        sys.exit(1)