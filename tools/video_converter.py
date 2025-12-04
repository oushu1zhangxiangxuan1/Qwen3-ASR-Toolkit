#!/usr/bin/env python3
"""
视频格式转换脚本
将输入MP4文件的前5分钟转换为多种视频格式
"""

import os
import subprocess
import sys
from pathlib import Path

# 支持的视频格式列表
SUPPORTED_FORMATS = {
    # 'mp4': {'ext': '.mp4', 'codec': 'libx264'},
    # 'avi': {'ext': '.avi', 'codec': 'libx264'},
    # 'mkv': {'ext': '.mkv', 'codec': 'libx264'},
    # 'mov': {'ext': '.mov', 'codec': 'libx264'},
    # 'flv': {'ext': '.flv', 'codec': 'libx264'},
    # 'webm': {'ext': '.webm', 'codec': 'libvpx-vp9'},
    # 'wmv': {'ext': '.wmv', 'codec': 'wmv2'},
    # '3gp': {'ext': '.3gp', 'codec': 'libx264'},
    # 'ogv': {'ext': '.ogv', 'codec': 'libtheora'},
    # 'm4v': {'ext': '.m4v', 'codec': 'libx264'},
    # 'ts': {'ext': '.ts', 'codec': 'libx264'},
    'mpg': {'ext': '.mpg', 'codec': 'mpeg2video'},
    'vob': {'ext': '.vob', 'codec': 'mpeg2video'},
}

def check_ffmpeg():
    """检查ffmpeg是否可用"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def get_video_duration(input_file):
    """获取视频总时长（秒）"""
    try:
        cmd = [
            'ffprobe', '-v', 'error', '-show_entries',
            'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1',
            str(input_file)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except subprocess.CalledProcessError as e:
        print(f"获取视频时长失败: {e}")
        return None

def extract_first_5_minutes(input_file, output_dir):
    """提取前5分钟并转换为多种格式"""
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"输入文件不存在: {input_file}")
        return False

    # 确保输出目录存在
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 获取视频时长
    duration = get_video_duration(input_file)
    if duration is None:
        return False

    # 计算5分钟或视频总时长（取较小值）
    extract_duration = min(300, duration)  # 300秒 = 5分钟
    print(f"视频总时长: {duration:.2f}秒")
    print(f"将提取前 {extract_duration:.2f}秒")

    # 基础文件名（不含扩展名）
    base_name = input_path.stem

    # 转换每种格式
    success_count = 0
    for format_name, format_info in SUPPORTED_FORMATS.items():
        output_file = output_path / f"{base_name}_5min{format_info['ext']}"
        
        print(f"\n正在转换为 {format_name.upper()} 格式...")
        
        # 构建ffmpeg命令
        cmd = [
            'ffmpeg',
            '-i', str(input_file),
            '-t', str(extract_duration),
            '-c:v', format_info['codec'],
            '-c:a', 'aac',  # 音频使用AAC编码
            '-strict', 'experimental',
            '-y',  # 覆盖已存在文件
            str(output_file)
        ]
        
        # 特殊格式处理
        if format_name == 'webm':
            cmd = [
                'ffmpeg',
                '-i', str(input_file),
                '-t', str(extract_duration),
                '-c:v', 'libvpx-vp9',
                '-c:a', 'libvorbis',
                '-y',
                str(output_file)
            ]
        elif format_name == 'ogv':
            cmd = [
                'ffmpeg',
                '-i', str(input_file),
                '-t', str(extract_duration),
                '-c:v', 'libtheora',
                '-c:a', 'libvorbis',
                '-y',
                str(output_file)
            ]
        elif format_name in ['wmv']:
            cmd = [
                'ffmpeg',
                '-i', str(input_file),
                '-t', str(extract_duration),
                '-c:v', 'wmv2',
                '-c:a', 'wmav2',
                '-y',
                str(output_file)
            ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✓ 成功创建: {output_file.name}")
            success_count += 1
        except subprocess.CalledProcessError as e:
            print(f"✗ 转换失败 {format_name}: {e.stderr.decode() if e.stderr else str(e)}")

    print(f"\n转换完成！成功转换 {success_count}/{len(SUPPORTED_FORMATS)} 种格式")
    return True

def main():
    """主函数"""
    if not check_ffmpeg():
        print("错误: 未找到ffmpeg，请确保已安装ffmpeg并添加到系统PATH")
        sys.exit(1)

    # 输入参数
    input_file = "/Users/zhangxiangxuan3/Documents/audio_test/20251114142732-张湘轩预定的会议-视频-1.mp4"
    output_dir = "/Users/zhangxiangxuan3/Documents/audio_test"

    print("=== 视频格式转换工具 ===")
    print(f"输入文件: {input_file}")
    print(f"输出目录: {output_dir}")
    print("支持格式: " + ", ".join(SUPPORTED_FORMATS.keys()))

    if extract_first_5_minutes(input_file, output_dir):
        print("\n所有转换任务完成！")
    else:
        print("\n转换过程中出现错误")
        sys.exit(1)

if __name__ == "__main__":
    main()