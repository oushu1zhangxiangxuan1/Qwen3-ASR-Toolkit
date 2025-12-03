import json
import requests
import logging
from typing import List, Dict, Any
import re
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class SRTSegment:
    """SRT字幕段"""
    def __init__(self, index: str, start_time: str, end_time: str, content: str):
        self.index = index
        self.start_time = start_time
        self.end_time = end_time
        self.content = content

class Segment:
    """语义分段"""
    def __init__(self, start_time: str, end_time: str, summary: str, srt: List[Dict[str, str]]):
        self.start_time = start_time
        self.end_time = end_time
        self.summary = summary
        self.srt = srt

class LLMSegment:
    """LLM返回的分段"""
    def __init__(self, start_index: str, end_index: str, summary: str):
        self.start_index = start_index
        self.end_index = end_index
        self.summary = summary

class LLMResponse:
    """LLM完整响应"""
    def __init__(self, full_summary: str, segments: list):
        self.full_summary = full_summary
        self.segments = segments

class SegmentsProcessor:
    """语义分段处理器"""
    
    def __init__(self, llm_url: str, llm_model: str, llm_key: str):
        self.llm_url = llm_url
        self.llm_model = llm_model
        self.llm_key = llm_key
        
    def parse_srt(self, srt_content: str) -> List[SRTSegment]:
        """解析SRT内容为结构化数据"""
        srt_segments = []
        
        # 使用正则表达式匹配SRT格式
        pattern = r'(\d+)\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.*?)(?=\n\d+\n|\Z)'
        matches = re.findall(pattern, srt_content, re.DOTALL)
        
        for match in matches:
            index, start_time, end_time, content = match
            content = content.strip()
            srt_segments.append(SRTSegment(index, start_time, end_time, content))
        
        return srt_segments
    
    def time_to_seconds(self, time_str: str) -> float:
        """将时间字符串转换为秒数"""
        time_parts = time_str.replace(',', '.').split(':')
        hours = int(time_parts[0])
        minutes = int(time_parts[1])
        seconds = float(time_parts[2])
        return hours * 3600 + minutes * 60 + seconds
    
    def seconds_to_time(self, seconds: float) -> str:
        """将秒数转换为时间字符串"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        milliseconds = int((secs % 1) * 1000)
        secs = int(secs)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
    
    def create_prompt(self, srt_list: List[Dict[str, str]]) -> str:
        """创建用于LLM的prompt"""
        from qwen3_asr_toolkit.prompt_templates import get_segments_analysis_prompt
        return get_segments_analysis_prompt(srt_list)
    
    def call_llm(self, prompt: str) -> tuple[str, List[LLMSegment]]:
        """调用LLM API获取分段结果和全文总结"""
        if not all([self.llm_url, self.llm_model, self.llm_key]):
            logger.warning("LLM配置不完整，跳过语义分段")
            return "", []
        
        headers = {
            "Authorization": f"Bearer {self.llm_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.llm_model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 16384
            # TODO: 这俩也改为配置和入参
        }
        
        try:
            response = requests.post(self.llm_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # 清理可能的markdown格式
            content = content.strip()
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            llm_response = json.loads(content)
            
            full_summary = llm_response.get('full_summary', '')
            segments_data = llm_response.get('segments', [])
            
            segments = []
            for seg in segments_data:
                segments.append(LLMSegment(
                    start_index=str(seg['start_index']),
                    end_index=str(seg['end_index']),
                    summary=seg['summary']
                ))
            
            return full_summary, segments
            
        except Exception as e:
            logger.error(f"调用LLM API失败: {e}")
            return "", []
    
    def merge_segments(self, srt_segments: List[SRTSegment], llm_segments: List[LLMSegment]) -> List[Dict[str, Any]]:
        """合并SRT和LLM分段结果"""
        segments = []
        
        for llm_seg in llm_segments:
            start_idx = int(llm_seg.start_index) - 1  # 转换为0-based索引
            end_idx = int(llm_seg.end_index) - 1
            
            if start_idx < 0 or end_idx >= len(srt_segments) or start_idx > end_idx:
                continue
            
            # 获取分段的时间范围
            start_time = srt_segments[start_idx].start_time
            end_time = srt_segments[end_idx].end_time
            
            # 构建SRT列表
            srt_list = []
            for i in range(start_idx, end_idx + 1):
                srt_list.append({
                    "start_time": srt_segments[i].start_time,
                    "end_time": srt_segments[i].end_time,
                    "content": srt_segments[i].content
                })
            
            segments.append({
                "start_time": start_time,
                "end_time": end_time,
                "summary": llm_seg.summary,
                "srt": srt_list
            })
        
        return segments
    
    def process_segments(self, srt_content: str) -> tuple[str, List[Dict[str, Any]]]:
        """处理SRT内容生成语义分段和全文总结"""
        if not srt_content.strip():
            return "", []
        
        # 解析SRT
        srt_segments = self.parse_srt(srt_content)
        if not srt_segments:
            return "", []
        
        # 转换为列表格式
        srt_list = [
            {
                "index": seg.index,
                "start_time": seg.start_time,
                "end_time": seg.end_time,
                "content": seg.content
            }
            for seg in srt_segments
        ]
        
        # 创建prompt并调用LLM
        prompt = self.create_prompt(srt_list)
        full_summary, llm_segments = self.call_llm(prompt)
        
        if not llm_segments:
            # 如果LLM调用失败，返回单个分段
            segments = [{
                "start_time": srt_segments[0].start_time,
                "end_time": srt_segments[-1].end_time,
                "summary": "自动摘要失败",
                "srt": srt_list
            }]
            return full_summary or "自动摘要失败", segments
        
        # 合并结果
        return full_summary, self.merge_segments(srt_segments, llm_segments)