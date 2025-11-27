#!/usr/bin/env python3
"""
简单的配置文件加载测试
"""

import os
import tempfile

def test_config():
    """测试配置文件加载"""
    print("🧪 测试配置文件加载...")
    
    # 创建临时配置文件
    test_config = """ASR_CONTEXT=测试上下文
ASR_NUM_THREADS=8
ASR_SERVICE_TYPE=qwen
DASHSCOPE_API_KEY=test_key123
"""
    
    # 创建临时 .env 文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
        f.write(test_config)
        env_file = f.name
    
    try:
        # 备份当前目录
        original_cwd = os.getcwd()
        
        # 切换到包含 .env 文件的目录
        env_dir = os.path.dirname(env_file)
        os.chdir(env_dir)
        
        # 创建 .env 文件
        with open('.env', 'w') as f:
            f.write(test_config)
        
        # 现在测试导入
        sys.path.insert(0, os.path.join(original_cwd, 'qwen3_asr_toolkit'))
        
        # 清除可能已导入的模块
        if 'server' in sys.modules:
            del sys.modules['server']
        
        from qwen3_asr_toolkit.server import service_config
        
        print("✅ 配置加载成功!")
        print(f"上下文: {service_config['context']}")
        print(f"线程数: {service_config['num_threads']}")
        print(f"服务类型: {service_config['service_type']}")
        print(f"DashScope密钥: {service_config['dashscope_api_key']}")
        
        # 验证配置
        assert service_config['context'] == '测试上下文'
        assert service_config['num_threads'] == 8
        assert service_config['service_type'] == 'qwen'
        assert service_config['dashscope_api_key'] == 'test_key123'
        
        print("✅ 配置验证通过!")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 恢复目录
        os.chdir(original_cwd)
        # 清理临时文件
        if os.path.exists(env_file):
            os.unlink(env_file)

if __name__ == "__main__":
    import sys
    if test_config():
        print("\n🎉 配置文件加载功能正常!")
    else:
        print("\n❌ 配置文件加载功能有问题。")
        sys.exit(1)