import os
import time
import random
import requests
import json
import base64

from pydub import AudioSegment
from logging_config import get_logger, log_exception


# 获取日志记录器
logger = get_logger(__name__)

API_RETRY_SLEEP = (1, 2)


language_code_mapping = {
    "ar": "Arabic",
    "zh": "Chinese",
    "en": "English",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "ja": "Japanese",
    "ko": "Korean",
    "pt": "Portuguese",
    "ru": "Russian",
    "es": "Spanish"
}


class JasrASR:
    def __init__(self, model: str = "", api_url:str = None, api_key:str = None, system_prompt:str = "", max_api_retry: int = 2, no_speech_uuid="asagufuydf"):
        self.model = model
        self.api_url = api_url
        self.api_key = api_key
        self.system_prompt = system_prompt
        self.max_api_retry = max_api_retry
        self.no_speech_uuid = no_speech_uuid
        self.no_speech_prompt = f"如果音频中没有可以转换为文本的内容，则只输出 {self.no_speech_uuid} ; 不要输出其他任何内容"

    def post_text_process(self, text, threshold=20):
        def fix_char_repeats(s, thresh):
            res = []
            i = 0
            n = len(s)
            while i < n:
                count = 1
                while i + count < n and s[i + count] == s[i]:
                    count += 1

                if count > thresh:
                    res.append(s[i])
                    i += count
                else:
                    res.append(s[i:i + count])
                    i += count
            return ''.join(res)

        def fix_pattern_repeats(s, thresh, max_len=20):
            n = len(s)
            min_repeat_chars = thresh * 2
            if n < min_repeat_chars:
                return s

            i = 0
            result = []
            while i <= n - min_repeat_chars:
                found = False
                for k in range(1, max_len + 1):
                    if i + k * thresh > n:
                        break

                    pattern = s[i:i + k]

                    valid = True
                    for rep in range(1, thresh):
                        start_idx = i + rep * k
                        if s[start_idx:start_idx + k] != pattern:
                            valid = False
                            break

                    if valid:
                        total_rep = thresh
                        end_index = i + thresh * k
                        while end_index + k <= n and s[end_index:end_index + k] == pattern:
                            total_rep += 1
                            end_index += k

                        result.append(pattern)
                        result.append(fix_pattern_repeats(s[end_index:], thresh, max_len))
                        i = n
                        found = True
                        break

                if found:
                    break
                else:
                    result.append(s[i])
                    i += 1

            if not found:
                result.append(s[i:])
            return ''.join(result)

        text = fix_char_repeats(text, threshold)
        return fix_pattern_repeats(text, threshold)

    def asr(self, wav_url: str, context: str = ""):
        origin_wav_url = wav_url
        if not wav_url.startswith("http"):
            assert os.path.exists(wav_url), f"{wav_url} not exists!"
            file_path = wav_url
            file_size = os.path.getsize(file_path)

            # file size > 10M
            # TODO: 大小限制改为配置
            if file_size > 10 * 1024 * 1024:
                # convert to mp3
                mp3_path = os.path.splitext(file_path)[0] + ".mp3"
                audio = AudioSegment.from_file(file_path)
                audio.export(mp3_path, format="mp3")
                wav_url = mp3_path

            wav_url = f"file://{wav_url}"
            # 读取音频文件并转为base64赋值给wav_url
            with open(file_path, 'rb') as audio_file:
                audio_data = audio_file.read()
                base64_audio = base64.b64encode(audio_data).decode('utf-8')
                wav_url = f"data:audio/wav;base64,{base64_audio}"

        # Submit the ASR task using custom API
        for _ in range(self.max_api_retry):
            try:
                # 打印JASR API URL（在请求前打印）
                logger.info(f"正在请求JASR API: {self.api_url}")
                
                # 构建请求数据
                messages = [
                    {
                        "role": "system",
                        "content": self.system_prompt + '' + self.no_speech_prompt
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": self.system_prompt + '' + self.no_speech_prompt},
                            {"type": "audio_url", "audio_url": {"url": wav_url}}
                        ]
                    }
                ]
                
                # 设置请求头
                headers = {
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                }

                req = {
                    "messages": messages
                }
                if self.model:
                    req["model"] = self.model
                
                # 发送请求
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=req,
                    timeout=300  # 5分钟超时 #TODO: 超时时间改为配置
                )
                
                if response.status_code != 200:
                    raise Exception(f"HTTP status_code: {response.status_code}, Response: {response.text}")
                
                result = response.json()
                
                # 解析返回结果
                if 'choices' in result and len(result['choices']) > 0:
                    choice = result['choices'][0]
                    if 'message' in choice and 'content' in choice['message']:
                        recog_text = choice['message']['content']
                        if self.no_speech_uuid in recog_text:
                            logger.warning(f"No speech found in {wav_url} , res : {recog_text}")
                            recog_text = ""
                    else:
                        recog_text = ""
                else:
                    recog_text = ""
                
                # 获取语言信息（如果可用）
                language = "Chinese"  # 默认语言，因为自定义服务可能没有返回语言信息
                
                return language, self.post_text_process(recog_text)
                
            except Exception as e:
                logger.warning(f"Retry {_ + 1}...  {origin_wav_url}\n{e}")
                if _ == self.max_api_retry - 1:  # 最后一次重试
                    log_exception(logger, e, f"{origin_wav_url} 任务失败")
                    raise Exception(f"{origin_wav_url} task failed!\n{e}")
                
            time.sleep(random.uniform(*API_RETRY_SLEEP))
        
        log_exception(logger, Exception(f"{origin_wav_url} task failed after {self.max_api_retry} retries!"))
        raise Exception(f"{origin_wav_url} task failed after {self.max_api_retry} retries!")


if __name__ == "__main__":
    jasr_asr = JasrASR(model="Qwen3-Omni-30B-A3B-Captioner-AWQ-4bit")
    asr_text = jasr_asr.asr(wav_url="/path/to/your/wav_file.wav")
    logger.info(f"ASR结果: {asr_text}")