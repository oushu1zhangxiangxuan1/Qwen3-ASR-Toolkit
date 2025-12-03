"""
Prompt模板文件
用于存储各种LLM调用的prompt模板
"""
## TODO: 不应小于60应该为配置
SEGMENTS_ANALYSIS_PROMPT = """你是一位专业的音频内容分析师，请根据提供的字幕内容进行语义分析和分段。

任务要求：
1. 根据语义内容将字幕合并成逻辑段落
2. 为每个段落提供简洁准确的摘要
3. 保持时间顺序，不要遗漏任何内容
4. 根据内容自然分段，不要强制平均分段
5. 每个语义分段的时间长度建议不少于60秒，避免过短的分段
6. 为整个音频内容提供一个简洁的全文总结

输入格式：
字幕列表（按时间顺序排列）：
{srt_content}

输出格式（JSON）：
{{
    "full_summary": "全文内容总结（50-100字）",
    "segments": [
        {{
            "start_index": "起始字幕索引",
            "end_index": "结束字幕索引",
            "summary": "段落内容摘要"
        }},
        ...
    ]
}}

请严格按照JSON格式输出，不要添加任何解释或额外内容。
"""

SUMMARY_PROMPT = """请为以下音频转录内容提供一个简洁的摘要：

{content}

要求：
1. 摘要长度控制在50-100字
2. 准确反映主要内容
3. 语言简洁明了
"""

CONTENT_ANALYSIS_PROMPT = """请分析以下音频转录内容：

{content}

请提供：
1. 主要内容摘要
2. 关键信息点
3. 内容主题分类
4. 情感倾向分析

输出格式为JSON：
{{
    "summary": "内容摘要",
    "key_points": ["要点1", "要点2", ...],
    "category": "内容分类",
    "sentiment": "情感倾向"
}}
"""

def get_segments_analysis_prompt(srt_list: list) -> str:
    """获取语义分段分析的prompt"""
    srt_content = ""
    for item in srt_list:
        srt_content += f"[{item['index']}] {item['start_time']} - {item['end_time']}: {item['content']}\n"
    
    return SEGMENTS_ANALYSIS_PROMPT.format(srt_content=srt_content)

def get_summary_prompt(content: str) -> str:
    """获取摘要分析的prompt"""
    return SUMMARY_PROMPT.format(content=content)

def get_content_analysis_prompt(content: str) -> str:
    """获取内容分析的prompt"""
    return CONTENT_ANALYSIS_PROMPT.format(content=content)