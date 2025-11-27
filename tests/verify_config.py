#!/usr/bin/env python3
"""
验证配置文件加载功能
"""

import os
import sys

def test_default_config():
    """测试默认配置（无配置文件）"""
    print("🧪 测试默认配置...")
    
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
    
    # 临时重命名 .env 文件
    if os.path.exists('.env'):
        os.rename('.env', '.env.backup')
    
    try:
        # 清除模块缓存
        if 'qwen3_asr_toolkit.server' in sys.modules:
            del sys.modules['qwen3_asr_toolkit.server']
        
        # 导入并检查默认配置
        from qwen3_asr_toolkit.server import service_config
        
        print("✅ 默认配置加载成功!")
        print(f"上下文: '{service_config['context']}'")
        print(f"线程数: {service_config['num_threads']}")
        print(f"服务类型: {service_config['service_type']}")
        print(f"保存SRT: {service_config['save_srt']}")
        print(f"静默模式: {service_config['silence']}")
        
        # 验证默认值
        assert service_config['context'] == ''
        assert service_config['num_threads'] == 4
        assert service_config['service_type'] == 'jasr'
        assert service_config['save_srt'] == True
        assert service_config['silence'] == True
        
        print("✅ 默认配置验证通过!")
        return True
        
    finally:
        # 恢复 .env 文件
        if os.path.exists('.env.backup'):
            os.rename('.env.backup', '.env')

def test_env_config():
    """测试环境变量配置"""
    print("\n🧪 测试环境变量配置...")
    
    # 设置环境变量
    test_env = {
        'ASR_CONTEXT': '测试环境上下文',
        'ASR_NUM_THREADS': '16',
        'ASR_SERVICE_TYPE': 'qwen',
        'DASHSCOPE_API_KEY': 'env_test_key',
        'ASR_SAVE_SRT': 'false',
        'ASR_SILENCE': 'false'
    }
    
    for key, value in test_env.items():
        os.environ[key] = value
    
    try:
        # 清除模块缓存
        if 'qwen3_asr_toolkit.server' in sys.modules:
            del sys.modules['qwen3_asr_toolkit.server']
        
        # 导入并检查配置
        from qwen3_asr_toolkit.server import service_config
        
        print("✅ 环境变量配置加载成功!")
        print(f"上下文: '{service_config['context']}'")
        print(f"线程数: {service_config['num_threads']}")
        print(f"服务类型: {service_config['service_type']}")
        print(f"保存SRT: {service_config['save_srt']}")
        print(f"静默模式: {service_config['silence']}")
        
        # 验证环境变量配置
        assert service_config['context'] == '测试环境上下文'
        assert service_config['num_threads'] == 16
        assert service_config['service_type'] == 'qwen'
        assert service_config['dashscope_api_key'] == 'env_test_key'
        assert service_config['save_srt'] == False
        assert service_config['silence'] == False
        
        print("✅ 环境变量配置验证通过!")
        return True
        
    finally:
        # 清理环境变量
        for key in test_env.keys():
            if key in os.environ:
                del os.environ[key]

def test_dotenv_config():
    """测试.env文件配置"""
    print("\n🧪 测试.env文件配置...")
    
    # 创建测试.env文件
    test_env_content = """# 测试配置
ASR_CONTEXT=文件配置上下文
ASR_NUM_THREADS=12
ASR_SERVICE_TYPE=qwen
DASHSCOPE_API_KEY=file_test_key
ASR_SAVE_SRT=false
ASR_SILENCE=true
"""
    
    with open('.env.test', 'w') as f:
        f.write(test_env_content)
    
    try:
        # 临时替换.env文件
        if os.path.exists('.env'):
            os.rename('.env', '.env.original')
        os.rename('.env.test', '.env')
        
        # 清除模块缓存
        if 'qwen3_asr_toolkit.server' in sys.modules:
            del sys.modules['qwen3_asr_toolkit.server']
        
        # 导入并检查配置
        from qwen3_asr_toolkit.server import service_config
        
        print("✅ .env文件配置加载成功!")
        print(f"上下文: '{service_config['context']}'")
        print(f"线程数: {service_config['num_threads']}")
        print(f"服务类型: {service_config['service_type']}")
        print(f"保存SRT: {service_config['save_srt']}")
        print(f"静默模式: {service_config['silence']}")
        
        # 验证文件配置
        assert service_config['context'] == '文件配置上下文'
        assert service_config['num_threads'] == 12
        assert service_config['service_type'] == 'qwen'
        assert service_config['dashscope_api_key'] == 'file_test_key'
        assert service_config['save_srt'] == False
        assert service_config['silence'] == True
        
        print("✅ .env文件配置验证通过!")
        return True
        
    finally:
        # 恢复原始.env文件
        if os.path.exists('.env'):
            os.unlink('.env')
        if os.path.exists('.env.original'):
            os.rename('.env.original', '.env')

if __name__ == "__main__":
    print("🚀 开始配置文件加载验证...\n")
    
    success = True
    
    # 测试默认配置
    if not test_default_config():
        success = False
    
    # 测试环境变量配置
    if not test_env_config():
        success = False
    
    # 测试.env文件配置
    if not test_dotenv_config():
        success = False
    
    if success:
        print("\n🎉 所有配置测试通过! 配置文件加载功能正常工作。")
        print("\n📋 使用说明:")
        print("1. 创建 .env 文件并配置参数")
        print("2. 或者直接设置环境变量")
        print("3. 未配置的参数将使用默认值")
        sys.exit(0)
    else:
        print("\n❌ 部分测试失败。")
        sys.exit(1)