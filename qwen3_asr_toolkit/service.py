import argparse
import os
import srt
import requests
import dashscope
import concurrent.futures
import re
import uuid

from datetime import datetime
from tqdm import tqdm
from datetime import timedelta
from collections import Counter
from urllib.parse import urlparse
from silero_vad import load_silero_vad
from qwen3asr import QwenASR
from jasr import JasrASR
from audio_tools import load_audio, process_vad, save_audio_file, WAV_SAMPLE_RATE
from logging_config import get_logger, log_exception
from urllib.parse import unquote


# 获取日志记录器
logger = get_logger(__name__)

def process_asr_transcription(
    input_file: str,
    context: str = "",
    dashscope_api_key: str = None,
    num_threads: int = 4,
    tmp_dir: str = None,
    save_srt: bool = False,
    silence: bool = False,
    service_type: str = "jasr",
    jasr_api_url: str = None,
    jasr_api_key: str = None,
    jasr_system_prompt: str = "返回音频对应的准确文本，并且不要输出冗余信息。",
    vad_segment_threshold: int = 120,
    max_audio_duration: int = 180,
    min_speech_duration_ms: int = 1500,
    min_silence_duration_ms: int = 500,
    max_api_retry: int = 2
):
    """
    处理ASR转录的核心函数
    
    Args:
        input_file: 输入音频文件路径
        context: 文本上下文内容
        dashscope_api_key: DashScope API密钥
        num_threads: 并行处理的线程数
        vad_segment_threshold: VAD分段阈值(秒) 切出来的最小音频分段长度
        tmp_dir: 临时目录路径
        save_srt: 是否保存SRT字幕文件
        silence: 是否静默模式
        service_type: ASR服务类型 ("qwen" 或 "jasr")
        jasr_api_url: JASR API服务URL
        jasr_api_key: JASR API密钥
        jasr_system_prompt: JASR服务的系统提示
        max_audio_duration: 最大音频时长(秒)，超过此值将使用VAD分段
        min_speech_duration_ms: 最小语音持续时间(毫秒)
        min_silence_duration_ms: 最小静音持续时间(毫秒)
    
    Returns:
        dict: 包含转录结果的字典
            - language: 检测到的语言
            - full_text: 完整转录文本
            - save_file: 保存的文本文件路径
            - srt_file: SRT文件路径 (如果save_srt为True)
    """
    
    # 设置默认临时目录
    UUID = str(uuid.uuid4())[:8]
    wav_dir_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{UUID}"
    if tmp_dir is None:
        tmp_dir = os.path.join(os.path.expanduser("~"), "asr-cache")

    wav_name = None
    # 检查输入文件是否存在
    if input_file.startswith(("http://", "https://")):
        try:
            response = requests.get(input_file, allow_redirects=True, timeout=5)
            if response.status_code >= 400:
                raise FileNotFoundError(f"returned status code {response.status_code}")
            content_disposition = response.headers.get('Content-Disposition')
            if content_disposition:
                wav_name = re.findall('filename="?([^"]+)"?', content_disposition)[0]
                wav_name = unquote(wav_name)
                wav_name = urlparse(wav_name)
                wav_name = os.path.basename(wav_name.path)                
                if not wav_name:
                    # TODO: 这里应该考虑如何支持视频和无后缀文件？
                    wav_name = f"audio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
            else:
                # 从URL中提取文件名
                parsed_url = urlparse(input_file)
                wav_name = os.path.basename(parsed_url.path)
                if not wav_name:
                    # TODO: 这里应该考虑如何支持视频和无后缀文件？
                    wav_name = f"audio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
            
            # 创建临时目录
            os.makedirs(tmp_dir, exist_ok=True)
            download_dir = os.path.join(tmp_dir, wav_dir_name)
            os.makedirs(download_dir, exist_ok=True)
            
            # 下载文件到临时目录
            download_path = os.path.join(download_dir, wav_name)
            with open(download_path, 'wb') as f:
                f.write(response.content)
            
            # 更新input_file为下载文件的绝对路径
            input_file = download_path
            logger.info(f"Downloaded file from {input_file} to {download_path}")
            
        except Exception as e:
            raise FileNotFoundError(f"HTTP link {input_file} does not exist or is inaccessible: {str(e)}")
    elif not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file \"{input_file}\" does not exist!")

    # 根据service_type初始化不同的ASR服务
    if service_type == "qwen":
        if dashscope_api_key:
            dashscope.api_key = dashscope_api_key
        else:
            assert "DASHSCOPE_API_KEY" in os.environ, f"Please set DASHSCOPE_API_KEY as an environment variable, or specify it with '-key' argument"
        asr_service = QwenASR(model="qwen3-asr-flash", max_api_retry=max_api_retry)
        service_name = "Qwen3-ASR-Flash"
    elif service_type == "jasr":
        # TODO: 这个model改为配置化
        asr_service = JasrASR(model="", api_url=jasr_api_url, api_key=jasr_api_key, system_prompt=jasr_system_prompt, max_api_retry=max_api_retry)
        service_name = "JASR"
        # 打印远端URL（仅在非静默模式下）
        logger.info(f"Using JASR API URL: {jasr_api_url or 'default'}")
    else:
        raise ValueError(f"Unsupported service type: {service_type}")

    wav = load_audio(input_file)
    logger.info(f"Loaded wav duration: {len(wav) / WAV_SAMPLE_RATE:.2f}s")

    # Segment wav exceeding max_audio_duration seconds
    if len(wav) / WAV_SAMPLE_RATE >= max_audio_duration:
        logger.info(f"Wav duration is longer than {max_audio_duration} seconds, initializing Silero VAD model for segmenting...")
        worker_vad_model = load_silero_vad(onnx=True)
        wav_list = process_vad(
            wav,
            worker_vad_model,
            segment_threshold_s=vad_segment_threshold,
            max_segment_threshold_s=max_audio_duration,
            min_speech_duration_ms=min_speech_duration_ms,
            min_silence_duration_ms=min_silence_duration_ms,
        )
    else:
        wav_list = [(0, len(wav), wav)]

    # Save processed audio to tmp dir
    if not wav_name:
        wav_name = os.path.basename(input_file)
    save_dir = os.path.join(tmp_dir, wav_dir_name)

    wav_path_list = []
    for idx, (_, _, wav_data) in enumerate(wav_list):
        wav_path = os.path.join(save_dir, f"{wav_name}_{idx}.wav")
        save_audio_file(wav_data, wav_path)
        wav_path_list.append(wav_path)

    # Multithread call ASR api
    results = []
    languages = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        future_dict = {
            executor.submit(asr_service.asr, wav_path, context): idx
            for idx, wav_path in enumerate(wav_path_list)
        }
        if not silence:
            pbar = tqdm(total=len(future_dict), desc=f"Calling {service_name} API")
        for future in concurrent.futures.as_completed(future_dict):
            idx = future_dict[future]
            try:
                language, recog_text = future.result()
                results.append((idx, recog_text))
                languages.append(language)
                if not silence:
                    pbar.update(1)
            except Exception as e:
                logger.error(f"处理音频段 {idx} 时发生错误")
                log_exception(logger, e)
                if not silence:
                    pbar.update(1)
        if not silence:
            pbar.close()

    # Sort and splice in the original order
    results.sort(key=lambda x: x[0])
    full_text = " ".join(text for _, text in results)
    language = Counter(languages).most_common(1)[0][0]

    if not silence:
        logger.info(f"Detected Language: {language}")
        logger.info(f"Full Transcription: {full_text}")

    # Delete tmp save dir
    # os.system(f"rm -rf {save_dir}")

    # Save full text to local file
    save_file = os.path.join(save_dir, os.path.splitext(wav_name)[0] + ".txt")
    # if os.path.exists(input_file):
    #     save_file = os.path.splitext(wav_file_abspath)[0] + ".txt"
    # else:
    #     save_file = os.path.splitext(urlparse(wav_file_abspath).path)[0].split('/')[-1] + '.txt'

    with open(save_file, 'w') as f:
        f.write(language + '\n')
        f.write(full_text + '\n')

    if not silence:
        logger.info(f"Full transcription of \"{input_file}\" from {service_name} API saved to \"{save_file}\"!")

    result = {
        "language": language,
        "full_text": full_text,
        "save_file": save_file
    }

    # Save subtitles to local SRT file
    if save_srt:
        subtitles = []
        for idx, result_item in enumerate(results):
            start_time = wav_list[idx][0] / WAV_SAMPLE_RATE
            end_time = wav_list[idx][1] / WAV_SAMPLE_RATE
            content = result_item[1]
            subtitles.append(srt.Subtitle(
                index=idx,
                start=timedelta(seconds=start_time),
                end=timedelta(seconds=end_time),
                content=content
            ))
        final_srt_content = srt.compose(subtitles)
        srt_file = os.path.splitext(save_file)[0] + ".srt"
        with open(srt_file, 'w') as f:
            f.write(final_srt_content)
        
        if not silence:
            logger.info(f"SRT subtitles of \"{input_file}\" from {service_name} API saved to \"{srt_file}\"!")
        
        result["srt_file"] = srt_file

    return result, input_file


# 保持向后兼容性 - 如果文件被直接运行，使用原有的参数解析
if __name__ == "__main__":
    def parse_args():
        parser = argparse.ArgumentParser(
            description="Python toolkit for the ASR API—parallel high‑throughput calls, robust long‑audio transcription, multi‑sample‑rate support."
        )
        parser.add_argument("--input-file", '-i', type=str, required=True, help="Input media file path")
        parser.add_argument("--context", '-c', type=str, default="", help="Any text context content for Qwen3-ASR-Flash")
        parser.add_argument("--dashscope-api-key", '-key', type=str, help="DashScope API key")
        parser.add_argument("--num-threads", '-j', type=int, default=4, help="Number of threads to use for parallel calls")
        parser.add_argument("--vad-segment-threshold", '-d', type=int, default=120, help="Segment threshold seconds for VAD")
        parser.add_argument("--tmp-dir", '-t', type=str, default=os.path.join(os.path.expanduser("~"), "asr-cache"), help="Temp directory path")
        parser.add_argument("--save-srt", '-srt', action="store_true", help="Save SRT subtitle file")
        parser.add_argument("--silence", '-s', action="store_true", help="Reduce the output info on the terminal")
        parser.add_argument("--service-type", type=str, choices=["qwen", "jasr"], default="jasr", help="ASR service type: qwen (QwenASR) or jasr (JasrASR), default: jasr")
        parser.add_argument("--jasr-api-url", type=str, help="JASR API service URL (overrides JASR_API_URL env var)")
        parser.add_argument("--jasr-api-key", type=str, help="JASR API key (overrides JASR_API_KEY env var)")
        parser.add_argument("--jasr-system-prompt", type=str, default="返回音频对应的准确文本，并且不要输出冗余信息。", help="System prompt for JASR service")
        parser.add_argument("--max-audio-duration", type=int, default=180, help="Maximum audio duration in seconds before VAD segmentation (default: 180)")
        return parser.parse_args()

    args = parse_args()
    
    # 调用新的函数
    result = process_asr_transcription(
        input_file=args.input_file,
        context=args.context,
        dashscope_api_key=args.dashscope_api_key,
        num_threads=args.num_threads,
        vad_segment_threshold=args.vad_segment_threshold,
        tmp_dir=args.tmp_dir,
        save_srt=args.save_srt,
        silence=args.silence,
        service_type=args.service_type,
        jasr_api_url=args.jasr_api_url,
        jasr_api_key=args.jasr_api_key,
        jasr_system_prompt=args.jasr_system_prompt,
        max_audio_duration=args.max_audio_duration
    )
    
    logger.info(f"ASR处理完成！结果保存在: {result['save_file']}")
    if 'srt_file' in result:
        logger.info(f"SRT字幕文件保存在: {result['srt_file']}")
