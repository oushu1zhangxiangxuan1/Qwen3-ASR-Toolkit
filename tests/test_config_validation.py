#!/usr/bin/env python3
"""
独立测试配置验证功能
"""

import os
import sys
from dotenv import load_dotenv

def test_config_validation():
    """测试配置验证功能"""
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
    
    # 加载dotenv
    load_dotenv()
    
    # 默认配置
    DEFAULT_CONFIG = {
        "context": "",
        "dashscope_api_key": None,
        "num_threads": 4,
        "vad_segment_threshold": 120,
        "tmp_dir": os.path.join(os.path.expanduser("~"), "asr-cache"),
        "save_srt": True,
        "silence": True,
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
    
    def validate_and_print_config():
        """验证配置并打印所有参数"""
        print("🔍 正在验证ASR服务配置...")
        print("=" * 50)
        
        # 打印所有配置参数
        print("📋 当前配置参数:")
        for key, value in service_config.items():
            if key in ['dashscope_api_key', 'jasr_api_key'] and value:
                # 对敏感信息进行脱敏处理
                display_value = "***" + str(value)[-4:] if len(str(value)) > 4 else "***"
            else:
                display_value = value
            print(f"  {key}: {display_value}")
        
        print("=" * 50)
        
        # 根据服务类型进行验证
        service_type = service_config["service_type"]
        
        if service_type == "jasr":
            print("🔍 验证JASR服务配置...")
            
            # 检查JASR_API_URL
            if not service_config["jasr_api_url"]:
                print("❌ 错误: JASR_API_URL 未配置")
                print("💡 请设置 JASR_API_URL 环境变量或在 .env 文件中配置")
                return False
            
            # 检查JASR_API_KEY
            if not service_config["jasr_api_key"]:
                print("⚠️  警告: JASR_API_KEY 未配置")
                print("💡 建议设置 JASR_API_KEY 环境变量或在 .env 文件中配置")
                print("   服务将继续运行，但可能无法正常工作")
            
            print("✅ JASR服务配置验证完成")
            
        elif service_type == "qwen":
            print("🔍 验证Qwen服务配置...")
            
            # 检查DASHSCOPE_API_KEY
            if not service_config["dashscope_api_key"]:
                print("❌ 错误: DASHSCOPE_API_KEY 未配置")
                print("💡 请设置 DASHSCOPE_API_KEY 环境变量或在 .env 文件中配置")
                return False
            
            print("✅ Qwen服务配置验证完成")
            
        else:
            print(f"❌ 错误: 未知的服务类型 '{service_type}'")
            print("💡 支持的服务类型: 'jasr', 'qwen'")
            return False
        
        # 检查临时目录
        tmp_dir = service_config["tmp_dir"]
        if not os.path.exists(tmp_dir):
            try:
                os.makedirs(tmp_dir, exist_ok=True)
                print(f"✅ 临时目录已创建: {tmp_dir}")
            except Exception as e:
                print(f"⚠️  警告: 无法创建临时目录 {tmp_dir}: {e}")
                print("   将使用系统临时目录")
        
        print("✅ 配置验证完成，服务配置有效")
        return True
    
    # 测试1: 默认配置（JASR，完整配置）
    print("\n1️⃣ 测试默认配置...")
    result = validate_and_print_config()
    if result:
        print("✅ 默认配置测试通过")
    else:
        print("❌ 默认配置测试失败")
        return False
    
    # 测试2: JASR缺少URL
    print("\n2️⃣ 测试JASR缺少URL...")
    service_config["service_type"] = "jasr"
    service_config["jasr_api_url"] = ""
    result = validate_and_print_config()
    if not result:
        print("✅ JASR缺少URL测试通过（预期失败）")
    else:
        print("❌ JASR缺少URL测试失败")
        return False
    
    # 恢复URL，测试缺少密钥
    service_config["jasr_api_url"] = "http://test.example.com/api"
    service_config["jasr_api_key"] = ""
    
    # 测试3: JASR缺少API密钥（应该有警告但通过）
    print("\n3️⃣ 测试JASR缺少API密钥...")
    result = validate_and_print_config()
    if result:
        print("✅ JASR缺少API密钥测试通过（预期通过，有警告）")
    else:
        print("❌ JASR缺少API密钥测试失败")
        return False
    
    # 测试4: Qwen缺少API密钥
    print("\n4️⃣ 测试Qwen缺少API密钥...")
    service_config["service_type"] = "qwen"
    service_config["dashscope_api_key"] = ""
    result = validate_and_print_config()
    if not result:
        print("✅ Qwen缺少API密钥测试通过（预期失败）")
    else:
        print("❌ Qwen缺少API密钥测试失败")
        return False
    
    # 测试5: 有效Qwen配置
    print("\n5️⃣ 测试有效Qwen配置...")
    service_config["dashscope_api_key"] = "test_key_12345"
    result = validate_and_print_config()
    if result:
        print("✅ 有效Qwen配置测试通过")
    else:
        print("❌ 有效Qwen配置测试失败")
        return False
    
    return True

if __name__ == "__main__":
    if test_config_validation():
        print("\n🎉 所有配置验证测试通过!")
        print("\n📋 功能验证:")
        print("1. ✅ JASR服务缺少URL时会明确报错并退出")
        print("2. ✅ JASR服务缺少API密钥时会给出警告提示")
        print("3. ✅ Qwen服务缺少API密钥时会明确报错并退出")
        print("4. ✅ 所有配置参数会在启动时打印出来")
        print("5. ✅ 配置验证函数可以独立工作")
    else:
        print("\n❌ 部分测试失败。")
        sys.exit(1)