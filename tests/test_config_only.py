#!/usr/bin/env python3
"""
只测试配置加载功能，不测试完整的服务器
"""

import os
import sys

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

# 加载dotenv
from dotenv import load_dotenv
load_dotenv()

# 默认配置
DEFAULT_CONFIG = {
    "context": "",
    "dashscope_api_key": None,
    "num_threads": 4,
    "vad_segment_threshold": 120,
    "tmp_dir": os.path.join(os.path.expanduser("~"), "asr-cache"),
    "save_srt": True,  # 默认保存SRT
    "silence": True,   # 默认静默模式
    "service_type": "jasr",
    "jasr_api_url": "http://114.67.228.119:6017/v1/chat/completions",
    "jasr_api_key": "19aa4df6-5882-809c-8000-099967893fdc",
    "jasr_system_prompt": "返回音频对应的准确文本，并且不要输出冗余信息。"
}

# 从环境变量加载配置，未配置时使用默认值
service_config = {
    "context": os.getenv("ASR_CONTEXT", DEFAULT_CONFIG["context"]),
    "dashscope_api_key": os.getenv("DASHSCOPE_API_KEY", DEFAULT_CONFIG["dashscope_api_key"]),
    "num_threads": int(os.getenv("ASR_NUM_THREADS", DEFAULT_CONFIG["num_threads"])),
    "vad_segment_threshold": int(os.getenv("ASR_VAD_SEGMENT_THRESHOLD", DEFAULT_CONFIG["vad_segment_threshold"])),
    "tmp_dir": os.getenv("ASR_TMP_DIR", DEFAULT_CONFIG["tmp_dir"]),
    "save_srt": os.getenv("ASR_SAVE_SRT", str(DEFAULT_CONFIG["save_srt"])).lower() == "true",
    "silence": os.getenv("ASR_SILENCE", str(DEFAULT_CONFIG["silence"])).lower() == "true",
    "service_type": os.getenv("ASR_SERVICE_TYPE", DEFAULT_CONFIG["service_type"]),
    "jasr_api_url": os.getenv("JASR_API_URL", DEFAULT_CONFIG["jasr_api_url"]),
    "jasr_api_key": os.getenv("JASR_API_KEY", DEFAULT_CONFIG["jasr_api_key"]),
    "jasr_system_prompt": os.getenv("JASR_SYSTEM_PROMPT", DEFAULT_CONFIG["jasr_system_prompt"])
}

def test_config():
    """测试配置"""
    print("🧪 测试配置加载...")
    print("✅ 配置加载成功!")
    print(f"上下文: '{service_config['context']}'")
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
        print(f"期望上下文: '{expected_context}', 实际: '{service_config['context']}'")
        print(f"期望线程数: {expected_threads}, 实际: {service_config['num_threads']}")
        print(f"期望服务类型: {expected_service_type}, 实际: {service_config['service_type']}")
        print(f"期望DashScope密钥: {expected_dashscope_key}, 实际: {service_config['dashscope_api_key']}")
        print(f"期望JASR URL: {expected_jasr_url}, 实际: {service_config['jasr_api_url']}")
        print(f"期望JASR密钥: {expected_jasr_key}, 实际: {service_config['jasr_api_key']}")
        return False

if __name__ == "__main__":
    if test_config():
        print("\n🎉 配置文件加载功能正常!")
    else:
        print("\n❌ 配置文件加载功能有问题。")
        sys.exit(1)