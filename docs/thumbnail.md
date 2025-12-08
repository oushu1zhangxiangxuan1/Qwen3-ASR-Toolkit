## 功能
1. 抽取并返回上传视频的首帧图
2. 首帧图需要根据参数支持输出位不同格式
    - 分辨率: 最大高度或最大高度变为280px
    - 长宽比保持原始长宽比
3. 通过接口的返回值字段，返回base64数值
4. 需要适配的接口有(qwen3_asr_toolkit/server.py):
    - async def process_audio_url
    - async def process_audio_file
5. 新增全局参数:
    - 是否需要缩略图
    - 缩略图格式
6. 接口新增参数:
    - 是否需要缩略图
    - 缩略图格式

## 其他逻辑
