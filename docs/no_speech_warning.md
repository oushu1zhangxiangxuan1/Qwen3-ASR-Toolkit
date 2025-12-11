1. 查看silero如何判断有无人声
2. 提示大模型在识别到没有人声的时候，返回一个特定UUID标识符，然后代码处理逻辑进行判断
3. 完全无人声的视频需要给前端warning提示

## TODO:
1. 使用Qwen3-Omni 本体进行测试
2. 使用whisper进行测试

##
1. get_speech_timestamps 的两个threshold配置为全局变量和API参数