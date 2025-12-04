#!/usr/bin/env python3
"""
音频格式转换脚本 - 固定路径版本
将固定WAV文件转换为所有支持的音频格式，使用并发处理
"""

import os
import sys
import subprocess
import concurrent.futures
from pathlib import Path

# 固定路径配置
INPUT_FILE = "/Users/zhangxiangxuan3/Documents/audio_test/audio_test.wav"
OUTPUT_DIR = "/Users/zhangxiangxuan3/Documents/audio_test/"

# 支持的音频格式列表（从WAV转换）
SUPPORTED_FORMATS = [
    # 'mp3',      # MP3格式
    # 'aac',      # AAC格式
    # 'flac',     # FLAC无损格式
    # 'ogg',      # OGG Vorbis格式
    # 'opus',     # Opus格式
    # 'm4a',      # M4A格式
    # 'wma',      # WMA格式
    # 'ac3',      # AC3格式
    # 'au',       # AU格式
    # 'aiff',     # AIFF格式
    # 'wav',       # WavPack格式
    'ape',      # APE格式
    'amr',      # AMR格式
]

def check_ffmpeg():
    """检查ffmpeg是否可用"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def convert_audio(output_format):
    """转换音频到指定格式"""
    input_path = Path(INPUT_FILE)
    output_filename = f"{input_path.stem}.{output_format}"
    output_path = Path(OUTPUT_DIR) / output_filename
    
    # 构建ffmpeg命令
    cmd = [
        'ffmpeg',
        '-i', str(input_path),
        '-y',  # 覆盖已存在文件
    ]
    
    # 根据格式添加特定参数
    format_configs = {
        'mp3': ['-codec:a', 'libmp3lame', '-q:a', '2'],
        'aac': ['-codec:a', 'aac', '-b:a', '192k'],
        'flac': ['-codec:a', 'flac'],
        'ogg': ['-codec:a', 'libvorbis', '-q:a', '5'],
        'opus': ['-codec:a', 'libopus', '-b:a', '128k'],
        'm4a': ['-codec:a', 'aac', '-b:a', '192k'],
        'wma': ['-codec:a', 'wmav2', '-b:a', '192k'],
        'ac3': ['-codec:a', 'ac3', '-b:a', '448k'],
        'amr': ['-codec:a', 'libopencore_amrnb', '-b:a', '12.2k'],
        'au': ['-codec:a', 'pcm_s16be'],
        'aiff': ['-codec:a', 'pcm_s16be'],
        'wv': ['-codec:a', 'wavpack'],
        'ape': ['-codec:a', 'ape'],
    }
    
    cmd.extend(format_configs.get(output_format, []))
    cmd.append(str(output_path))
    
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        return str(output_path.absolute())
    except subprocess.CalledProcessError as e:
        print(f"❌ 转换失败 {output_format}: {e}")
        return None

def print_conversion_plan():
    """打印转换计划"""
    input_path = Path(INPUT_FILE)
    output_path = Path(OUTPUT_DIR)
    
    print("=" * 70)
    print("🎵 音频格式转换计划")
    print("=" * 70)
    print(f"📁 输入文件: {input_path.absolute()}")
    print(f"📂 输出目录: {output_path.absolute()}")
    print(f"🎯 转换格式: {len(SUPPORTED_FORMATS)} 种")
    print()
    print("📋 即将生成的文件:")
    
    output_files = []
    for fmt in SUPPORTED_FORMATS:
        output_filename = f"{input_path.stem}.{fmt}"
        full_path = (output_path / output_filename).absolute()
        output_files.append(str(full_path))
        print(f"   📄 {full_path}")
    
    print("=" * 70)
    return output_files

def main():
    """主函数"""
    print("🚀 开始音频格式转换...")
    
    # 检查输入文件
    if not os.path.exists(INPUT_FILE):
        print(f"❌ 错误: 输入文件不存在: {INPUT_FILE}")
        sys.exit(1)
    
    # 检查ffmpeg
    if not check_ffmpeg():
        print("❌ 错误: 未找到ffmpeg，请先安装: brew install ffmpeg")
        sys.exit(1)
    
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 打印转换计划
    output_files = print_conversion_plan()
    
    # 开始转换
    print("⚡ 开始并发转换...")
    print()
    
    successful = 0
    failed = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        # 提交所有转换任务
        future_to_format = {
            executor.submit(convert_audio, fmt): fmt
            for fmt in SUPPORTED_FORMATS
        }
        
        # 收集结果
        for future in concurrent.futures.as_completed(future_to_format):
            fmt = future_to_format[future]
            try:
                result = future.result()
                if result:
                    print(f"✅ {fmt.upper()}: 转换成功")
                    successful += 1
                else:
                    print(f"❌ {fmt.upper()}: 转换失败")
                    failed += 1
            except Exception as e:
                print(f"❌ {fmt.upper()}: 转换异常 - {e}")
                failed += 1
    
    print()
    print("=" * 70)
    print("🎉 转换完成!")
    print(f"✅ 成功: {successful} 个文件")
    print(f"❌ 失败: {failed} 个文件")
    print("=" * 70)
    
    # 再次输出所有结果文件路径
    print()
    print("📁 生成的文件列表:")
    for file_path in output_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} (转换失败)")

if __name__ == "__main__":
    main()