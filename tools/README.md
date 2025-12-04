# 视频格式转换工具

## 功能说明
将指定的MP4视频文件前5分钟转换为多种主流视频格式。

## 支持的格式
- **MP4** - H.264编码
- **AVI** - H.264编码
- **MKV** - H.264编码
- **MOV** - H.264编码
- **FLV** - H.264编码
- **WebM** - VP9编码
- **WMV** - WMV2编码
- **3GP** - H.264编码
- **OGV** - Theora编码
- **M4V** - H.264编码
- **MPG** - MPEG-2编码
- **VOB** - MPEG-2编码
- **TS** - H.264编码

## 使用方式

### 方法1: Python脚本（推荐）
```bash
# 直接运行
python3 tools/video_converter.py

# 或指定自定义参数
python3 tools/video_converter.py --input /path/to/video.mp4 --output /path/to/output/
```

### 方法2: Shell脚本
```bash
# 运行Shell脚本
./tools/video_converter.sh
```

## 输出文件
转换后的文件将保存在指定输出目录，文件名格式为：
```
原文件名_5min.格式扩展名
```

例如：
- `20251114142732-张湘轩预定的会议-视频-1_5min.mp4`
- `20251114142732-张湘轩预定的会议-视频-1_5min.avi`
- `20251114142732-张湘轩预定的会议-视频-1_5min.mkv`
- ...

## 依赖要求
- **ffmpeg** - 必须安装并添加到系统PATH
- **Python 3.x** - 用于Python脚本（可选）
- **bash** - 用于Shell脚本（Linux/macOS）

## 安装ffmpeg
### macOS
```bash
brew install ffmpeg
```

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install ffmpeg
```

### Windows
从 https://ffmpeg.org/download.html 下载并安装，将ffmpeg添加到系统PATH。

## 注意事项
1. 脚本会自动检测视频时长，如果视频不足5分钟则提取全部内容
2. 输出文件会覆盖同名文件
3. 转换过程可能需要较长时间，取决于视频大小和系统性能
4. 建议在有足够磁盘空间的环境下运行

## 故障排除
- **"未找到ffmpeg"** - 确保ffmpeg已正确安装并添加到PATH
- **"输入文件不存在"** - 检查输入文件路径是否正确
- **转换失败** - 检查磁盘空间是否充足，或尝试单个格式转换