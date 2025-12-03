## TODO
1. 按后面的要求升级server.py中下面这两个函数
```py
@app.post("/asr", response_model=ASRResponse)
async def process_audio_file

@app.post("/asr/url", response_model=ASRResponse)
async def process_audio_ur
```
2. 接口返回结构升级至
```json
{
    "txt":"音频转录全文",
    "srt":"音频转录srt",
    "segments":[ // 根据语义分段合并后的结果
        {
            "start_time":"",
            "end_time":"",
            "summary":"本段文本摘要",
            "srt":[{
                "start_time":"",
                "end_time":"",
                "content":""
            },{
                "start_time":"",
                "end_time":"",
                "content":""
            }]
        }
    ]
}
```
3. 新增支持一个入参: need_segments
    - 当need_segments=True时，segments需要走逻辑与赋值内容；否则，返回空列表
    - need_segments同时需要放在.env .env.example docker/.env.example 三个文件中，以及service_config中
4. 新增全局配置和API入参
    - LLM:
            llm_url
            llm_model
            llm_key
    - 同时需要放在.env .env.example docker/.env.example 三个文件中，以及service_config中
5. segments 生成的逻辑:
    1. 当need_segments=True时
    2. 使用srt构造一个下面列表格式srt_list
        ```json
        [
            {
                "index":"",
                "start_time":"",
                "end_time":"",
                "content":""
            },
            {
                "index":"",
                "start_time":"",
                "end_time":"",
                "content":""
            },
            ...
            {
                "index":"",
                "start_time":"",
                "end_time":"",
                "content":""
            }
        ]
        ```
    3. 生成一个Prompt文件及内容，将此Prompt结合srt_list输入给大模型，让大模型按顺序为字幕进行语义合并、分段并总结(可按语义自行判断分段数量)，并输出下面结构 llm_segments
        ```json
        [
            {
                "start_index":"",
                "end_index":"",
                "summary":""
            },
            {
                "start_index":"",
                "end_index":"",
                "summary":""
            },
            ...
            {
                "start_index":"",
                "end_index":"",
                "summary":""
            },
            {
                "start_index":"",
                "end_index":"",
                "summary":""
            }
        ]
        ```
    4. 根据src_list 和 llm_segments合并成下面最终的结构，并赋值给返回结构体的segments字段
        ```json
        [ // 根据语义分段合并后的结果
            {
                "start_time":"",
                "end_time":"",
                "summary":"本段文本摘要",
                "srt":[{
                    "start_time":"",
                    "end_time":"",
                    "content":""
                },{
                    "start_time":"",
                    "end_time":"",
                    "content":""
                }]
            }
        ]
        ```
6.  不要修改process_asr_transcription函数，在process_asr_transcription调用结果后面，对结果进行上述处理，处理逻辑最好也函数化，便于复用

## TODO-V2
1. 接口返回结构升级至
```json
{
    "txt":"音频转录全文",
    "srt":"音频转录srt",
    "summary":"全文内容总结",
    "segments":[ // 根据语义分段合并后的结果
        {
            "start_time":"",
            "end_time":"",
            "summary":"本段文本摘要",
            "srt":[{
                "start_time":"",
                "end_time":"",
                "content":""
            },{
                "start_time":"",
                "end_time":"",
                "content":""
            }]
        }
    ]
}
```

2. "全文内容总结" 只在need_segments=True执行其逻辑，否则赋值为空字符串
3. 让大模型也给出全文总结，同时提示大模型，每个语义分段的时间不要太短