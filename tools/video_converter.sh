#!/bin/bash
# 视频格式转换Shell脚本
# 将输入MP4文件的前5分钟转换为多种视频格式

# 设置输入和输出路径
INPUT_FILE="/Users/zhangxiangxuan3/Documents/audio_test/20251114142732-张湘轩预定的会议-视频-1.mp4"
OUTPUT_DIR="/Users/zhangxiangxuan3/Documents/audio_test"

# 检查ffmpeg是否安装
if ! command -v ffmpeg &> /dev/null; then
    echo "错误: 未找到ffmpeg，请先安装ffmpeg"
    exit 1
fi

# 检查输入文件是否存在
if [ ! -f "$INPUT_FILE" ]; then
    echo "错误: 输入文件不存在: $INPUT_FILE"
    exit 1
fi

# 创建输出目录
mkdir -p "$OUTPUT_DIR"

# 获取视频时长（秒）
DURATION=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$INPUT_FILE")
if [ -z "$DURATION" ]; then
    echo "错误: 无法获取视频时长"
    exit 1
fi

# 计算提取时长（5分钟或视频总时长，取较小值）
EXTRACT_DURATION=$(echo "$DURATION 300" | awk '{print ($1 < $2) ? $1 : $2}')
echo "视频总时长: ${DURATION}秒"
echo "将提取前 ${EXTRACT_DURATION}秒"

# 获取基础文件名
BASENAME=$(basename "$INPUT_FILE" .mp4)

# 定义支持的格式和对应的编码器
declare -A FORMATS=(
    ["mp4"]="libx264"
    ["avi"]="libx264"
    ["mkv"]="libx264"
    ["mov"]="libx264"
    ["flv"]="libx264"
    ["webm"]="libvpx-vp9"
    ["wmv"]="wmv2"
    ["3gp"]="libx264"
    ["ogv"]="libtheora"
    ["m4v"]="libx264"
    ["mpg"]="mpeg2video"
    ["vob"]="mpeg2video"
    ["ts"]="libx264"
)

# 转换函数
convert_format() {
    local format=$1
    local codec=$2
    local output_file="${OUTPUT_DIR}/${BASENAME}_5min.${format}"
    
    echo -e "\n正在转换为 ${format^^} 格式..."
    
    # 特殊格式处理
    case $format in
        "webm")
            ffmpeg -i "$INPUT_FILE" -t "$EXTRACT_DURATION" -c:v libvpx-vp9 -c:a libvorbis -y "$output_file"
            ;;
        "ogv")
            ffmpeg -i "$INPUT_FILE" -t "$EXTRACT_DURATION" -c:v libtheora -c:a libvorbis -y "$output_file"
            ;;
        "wmv")
            ffmpeg -i "$INPUT_FILE" -t "$EXTRACT_DURATION" -c:v wmv2 -c:a wmav2 -y "$output_file"
            ;;
        *)
            ffmpeg -i "$INPUT_FILE" -t "$EXTRACT_DURATION" -c:v "$codec" -c:a aac -strict experimental -y "$output_file"
            ;;
    esac
    
    if [ $? -eq 0 ]; then
        echo "✓ 成功创建: $(basename "$output_file")"
        return 0
    else
        echo "✗ 转换失败: $format"
        return 1
    fi
}

# 主转换流程
echo "=== 视频格式转换工具 ==="
echo "输入文件: $INPUT_FILE"
echo "输出目录: $OUTPUT_DIR"
echo "支持格式: ${!FORMATS[@]}"

SUCCESS_COUNT=0
TOTAL_COUNT=${#FORMATS[@]}

# 转换所有格式
for format in "${!FORMATS[@]}"; do
    if convert_format "$format" "${FORMATS[$format]}"; then
        ((SUCCESS_COUNT++))
    fi
done

echo -e "\n转换完成！成功转换 ${SUCCESS_COUNT}/${TOTAL_COUNT} 种格式"

if [ $SUCCESS_COUNT -eq $TOTAL_COUNT ]; then
    echo "所有转换任务成功完成！"
else
    echo "部分格式转换失败，请检查错误信息"
fi