# 音频格式转换工具使用说明

## 功能概述
这个工具可以将WAV音频文件转换为13种不同的音频格式，支持并发处理以提高转换效率。

## 支持的格式
- **mp3** - MP3格式（MPEG音频层3）
- **aac** - AAC格式（高级音频编码）
- **flac** - FLAC无损格式
- **ogg** - OGG Vorbis格式
- **opus** - Opus格式
- **m4a** - M4A格式
- **wma** - WMA格式
- **ac3** - AC3格式
- **amr** - AMR格式
- **au** - AU格式
- **aiff** - AIFF格式
- **wv** - WavPack格式
- **ape** - APE格式

## 使用方法

### 方法1：使用一键脚本（推荐）
```bash
# 使用默认参数
./run_audio_converter.sh

# 指定输入文件和输出目录
./run_audio_converter.sh /path/to/input.wav /path/to/output_dir
```

### 方法2：直接使用Python脚本
```bash
# 基本用法
python3 audio_converter.py /Users/zhangxiangxuan3/Documents/audio_test/audio_test.wav

# 指定输出目录和并发数
python3 audio_converter.py input.wav -o ./output -c 4

# 只转换特定格式
python3 audio_converter.py input.wav -f mp3 aac flac
```

## 参数说明
- `input_file`: 输入的WAV文件路径
- `-o, --output-dir`: 输出目录（默认：./output）
- `-c, --concurrent`: 并发线程数（默认：4）
- `-f, --formats`: 指定转换格式（默认：所有支持的格式）

## 示例输出
```
============================================================
音频格式转换计划
============================================================
输入文件: /Users/zhangxiangxuan3/Documents/audio_test/audio_test.wav
输出目录: /Users/zhangxiangxuan3/Documents/audio_test/converted
转换格式: 13 种

即将生成的文件:
  - /Users/zhangxiangxuan3/Documents/audio_test/converted/audio_test.mp3
  - /Users/zhangxiangxuan3/Documents/audio_test/converted/audio_test.aac
  - /Users/zhangxiangxuan3/Documents/audio_test/converted/audio_test.flac
  ...
============================================================
```

## 依赖要求
- Python 3.6+
- ffmpeg（可通过 `brew install ffmpeg` 安装）

## 注意事项
1. 转换前会显示所有即将生成的文件路径
2. 支持并发处理，默认使用4个线程
3. 转换过程会显示实时进度
4. 已存在的文件会被自动覆盖
5. 转换完成后会显示成功/失败统计