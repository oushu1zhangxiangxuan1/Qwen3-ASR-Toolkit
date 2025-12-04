#!/usr/bin/env python3
"""
音频格式转换脚本
将WAV文件转换为多种音频格式，支持并发处理
"""

import os
import sys
import subprocess
import concurrent.futures
from pathlib import Path
import argparse

# 支持的音频格式列表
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
    'amr',      # AMR格式
    'ape',      # APE格式
]

def check_ffmpeg():
    """检查ffmpeg是否可用"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def convert_audio(input_file, output_format, output_dir):
    """转换单个音频文件到指定格式"""
    input_path = Path(input_file)
    output_filename = f"{input_path.stem}.{output_format}"
    output_path = Path(output_dir) / output_filename
    
    # 构建ffmpeg命令
    cmd = [
        'ffmpeg',
        '-i', str(input_path),
        '-y',  # 覆盖已存在文件
    ]
    
    # 根据格式添加特定参数
    if output_format == 'mp3':
        cmd.extend(['-codec:a', 'libmp3lame', '-q:a', '2'])
    elif output_format == 'aac':
        cmd.extend(['-codec:a', 'aac', '-b:a', '192k'])
    elif output_format == 'flac':
        cmd.extend(['-codec:a', 'flac'])
    elif output_format == 'ogg':
        cmd.extend(['-codec:a', 'libvorbis', '-q:a', '5'])
    elif output_format == 'opus':
        cmd.extend(['-codec:a', 'libopus', '-b:a', '128k'])
    elif output_format == 'm4a':
        cmd.extend(['-codec:a', 'aac', '-b:a', '192k'])
    elif output_format == 'wma':
        cmd.extend(['-codec:a', 'wmav2', '-b:a', '192k'])
    elif output_format == 'ac3':
        cmd.extend(['-codec:a', 'ac3', '-b:a', '448k'])
    elif output_format == 'amr':
        cmd.extend(['-codec:a', 'libopencore_amrnb', '-b:a', '12.2k'])
    elif output_format == 'au':
        cmd.extend(['-codec:a', 'pcm_s16be'])
    elif output_format == 'aiff':
        cmd.extend(['-codec:a', 'pcm_s16be'])
    elif output_format == 'wv':
        cmd.extend(['-codec:a', 'wavpack'])
    elif output_format == 'ape':
        cmd.extend(['-codec:a', 'ape'])
    
    cmd.append(str(output_path))
    
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        return str(output_path)
    except subprocess.CalledProcessError as e:
        print(f"转换失败 {output_format}: {e}")
        return None

def print_conversion_plan(input_file, output_dir, formats):
    """打印转换计划"""
    input_path = Path(input_file)
    print("=" * 60)
    print("音频格式转换计划")
    print("=" * 60)
    print(f"输入文件: {input_path.absolute()}")
    print(f"输出目录: {Path(output_dir).absolute()}")
    print(f"转换格式: {len(formats)} 种")
    print()
    print("即将生成的文件:")
    
    for fmt in formats:
        output_filename = f"{input_path.stem}.{fmt}"
        output_path = Path(output_dir) / output_filename
        print(f"  - {output_path.absolute()}")
    
    print("=" * 60)

def main():
    parser = argparse.ArgumentParser(description='音频格式转换工具')
    parser.add_argument('input_file', help='输入WAV文件路径')
    parser.add_argument('-o', '--output-dir', default='./output', 
                        help='输出目录 (默认: ./output)')
    parser.add_argument('-c', '--concurrent', type=int, default=4,
                        help='并发线程数 (默认: 4)')
    parser.add_argument('-f', '--formats', nargs='*', 
                        help='指定转换格式 (默认: 所有支持的格式)')
    
    args = parser.parse_args()
    
    # 检查输入文件
    if not os.path.exists(args.input_file):
        print(f"错误: 输入文件不存在: {args.input_file}")
        sys.exit(1)
    
    # 检查ffmpeg
    if not check_ffmpeg():
        print("错误: 未找到ffmpeg，请先安装ffmpeg")
        sys.exit(1)
    
    # 创建输出目录
    os.makedirs(args.output_dir, exist_ok=True)
    
    # 确定转换格式
    formats = args.formats if args.formats else SUPPORTED_FORMATS
    
    # 打印转换计划
    print_conversion_plan(args.input_file, args.output_dir, formats)
    
    # 确认是否继续
    try:
        input("按回车键开始转换，或按Ctrl+C取消...")
    except KeyboardInterrupt:
        print("\n转换已取消")
        sys.exit(0)
    
    # 并发转换
    print(f"\n开始转换，使用 {args.concurrent} 个并发线程...")
    
    successful = 0
    failed = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrent) as executor:
        # 提交所有转换任务
        future_to_format = {
            executor.submit(convert_audio, args.input_file, fmt, args.output_dir): fmt
            for fmt in formats
        }
        
        # 收集结果
        for future in concurrent.futures.as_completed(future_to_format):
            fmt = future_to_format[future]
            try:
                result = future.result()
                if result:
                    print(f"✓ {fmt}: 转换成功")
                    successful += 1
                else:
                    print(f"✗ {fmt}: 转换失败")
                    failed += 1
            except Exception as e:
                print(f"✗ {fmt}: 转换异常 - {e}")
                failed += 1
    
    print("\n" + "=" * 60)
    print("转换完成!")
    print(f"成功: {successful} 个文件")
    print(f"失败: {failed} 个文件")
    print("=" * 60)

if __name__ == "__main__":
    main()