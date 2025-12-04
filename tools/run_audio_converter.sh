#!/bin/bash
# 音频转换脚本 - 一键执行
# 使用方法: ./run_audio_converter.sh [输入文件] [输出目录]

# 默认参数
INPUT_FILE="${1:-/Users/zhangxiangxuan3/Documents/audio_test/audio_test.wav}"
OUTPUT_DIR="${2:-/Users/zhangxiangxuan3/Documents/audio_test/converted}"

# 检查输入文件
if [ ! -f "$INPUT_FILE" ]; then
    echo "错误: 输入文件不存在: $INPUT_FILE"
    echo "请提供正确的WAV文件路径"
    exit 1
fi

# 检查Python脚本
if [ ! -f "tools/audio_converter.py" ]; then
    echo "错误: 找不到 audio_converter.py 脚本"
    exit 1
fi

# 检查ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "错误: 未安装ffmpeg，请先安装: brew install ffmpeg"
    exit 1
fi

echo "开始音频格式转换..."
echo "输入文件: $INPUT_FILE"
echo "输出目录: $OUTPUT_DIR"
echo

# 执行转换
python3 tools/audio_converter.py "$INPUT_FILE" -o "$OUTPUT_DIR" -c 4