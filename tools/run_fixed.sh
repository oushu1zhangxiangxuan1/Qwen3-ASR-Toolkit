#!/bin/bash
# 一键音频转换脚本 - 固定路径版本
# 无需参数，直接执行

echo "🎵 开始音频格式转换..."
echo "📁 输入文件: /Users/zhangxiangxuan3/Documents/audio_test/audio_test.wav"
echo "📂 输出目录: /Users/zhangxiangxuan3/Documents/audio_test/"
echo

# 检查Python脚本
if [ ! -f "tools/audio_converter_fixed.py" ]; then
    echo "❌ 错误: 找不到 audio_converter_fixed.py 脚本"
    exit 1
fi

# 检查ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ 错误: 未安装ffmpeg，请先安装: brew install ffmpeg"
    exit 1
fi

# 执行转换
python3 tools/audio_converter_fixed.py

echo
echo "✅ 转换完成！"