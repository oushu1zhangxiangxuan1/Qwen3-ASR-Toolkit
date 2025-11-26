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


def parse_args():
    parser = argparse.ArgumentParser(
        description="Python toolkit for the Qwen3-ASR API—parallel high‑throughput calls, robust long‑audio transcription, multi‑sample‑rate support."
    )
    parser.add_argument("--input-file", '-i', type=str, required=True, help="Input media file path")
    parser.add_argument("--context", '-c', type=str, default="", help="Any text context content for Qwen3-ASR-Flash")
    parser.add_argument("--dashscope-api-key", '-key', type=str, help="DashScope API key")
    parser.add_argument("--num-threads", '-j', type=int, default=4, help="Number of threads to use for parallel calls")
    parser.add_argument("--vad-segment-threshold", '-d', type=int, default=120, help="Segment threshold seconds for VAD")
    parser.add_argument("--tmp-dir", '-t', type=str, default=os.path.join(os.path.expanduser("~"), "qwen3-asr-cache"), help="Temp directory path")
    parser.add_argument("--save-srt", '-srt', action="store_true", help="Save SRT subtitle file")
    parser.add_argument("--silence", '-s', action="store_true", help="Reduce the output info on the terminal")
    parser.add_argument("--service-type", type=str, choices=["qwen", "jasr"], default="jasr", help="ASR service type: qwen (QwenASR) or jasr (JasrASR), default: jasr")
    parser.add_argument("--jasr-api-url", type=str, help="JASR API service URL (overrides JASR_API_URL env var)")
    parser.add_argument("--jasr-api-key", type=str, help="JASR API key (overrides JASR_API_KEY env var)")
    parser.add_argument("--jasr-system-prompt", type=str, default="返回音频对应的准确文本，并且不要输出冗余信息。", help="System prompt for JASR service")
    return parser.parse_args()


def main():
    args = parse_args()
    input_file = args.input_file
    context = args.context
    dashscope_api_key = args.dashscope_api_key
    num_threads = args.num_threads
    vad_segment_threshold = args.vad_segment_threshold
    tmp_dir = args.tmp_dir
    save_srt = args.save_srt
    silence = args.silence
    service_type = args.service_type
    jasr_api_url = args.jasr_api_url
    jasr_api_key = args.jasr_api_key
    jasr_system_prompt = args.jasr_system_prompt

    input_file = "http://114.67.228.119:6014/api/v1/download-shared-object/aHR0cDovLzEyNy4wLjAuMTo5MDAwL3Rlc3QvWkhfMl8yLndhdj9YLUFtei1BbGdvcml0aG09QVdTNC1ITUFDLVNIQTI1NiZYLUFtei1DcmVkZW50aWFsPVhWUUxaSFBBSFMxTjVUWE03Q0pXJTJGMjAyNTExMjYlMkZ1cy1lYXN0LTElMkZzMyUyRmF3czRfcmVxdWVzdCZYLUFtei1EYXRlPTIwMjUxMTI2VDA5MTgxMlomWC1BbXotRXhwaXJlcz00MzIwMCZYLUFtei1TZWN1cml0eS1Ub2tlbj1leUpoYkdjaU9pSklVelV4TWlJc0luUjVjQ0k2SWtwWFZDSjkuZXlKaFkyTmxjM05MWlhraU9pSllWbEZNV2toUVFVaFRNVTQxVkZoTk4wTktWeUlzSW1WNGNDSTZNVGMyTkRFNU1ERXpNU3dpY0dGeVpXNTBJam9pYldsdWFXOWhaRzFwYmlKOS5WZllzcHp1d2lGb0xTVW91Ml81bVUxeG00aUZSY1Q5a2VSaHFkNDM4ZDdBeXl5aVB0NDVrLTEyMk5ScWxTaElvbXo0cFFld1drdmY2ZFNJYkRaTGJpUSZYLUFtei1TaWduZWRIZWFkZXJzPWhvc3QmdmVyc2lvbklkPW51bGwmWC1BbXotU2lnbmF0dXJlPWU1MTZjNTJmMzUzNTU4MzYyM2UxNTYxM2E3MmY0OGY0MGMwN2FlNzZlMjk2OTYxMDdmMGE5ZDc1MGRiNDY3MmM"

    wav_name = None
    # check if input file exists
    if input_file.startswith(("http://", "https://")):
        try:
            response = requests.get(input_file, allow_redirects=True, timeout=5)
            if response.status_code >= 400:
                raise FileNotFoundError(f"returned status code {response.status_code}")
            content_disposition = response.headers.get('Content-Disposition')
            if content_disposition:
                wav_name = re.findall('filename="?([^"]+)"?', content_disposition)[0]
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
        asr_service = QwenASR(model="qwen3-asr-flash")
        service_name = "Qwen3-ASR-Flash"
    elif service_type == "jasr":
        # 设置JASR环境变量
        if jasr_api_url:
            os.environ["JASR_API_URL"] = jasr_api_url
        if jasr_api_key:
            os.environ["JASR_API_KEY"] = jasr_api_key
        
        # 检查必要的JASR配置
        if not os.environ.get("JASR_API_URL") and not jasr_api_url:
            raise ValueError("Please set JASR_API_URL as an environment variable, or specify it with '--jasr-api-url' argument")
        if not os.environ.get("JASR_API_KEY") and not jasr_api_key:
            raise ValueError("Please set JASR_API_KEY as an environment variable, or specify it with '--jasr-api-key' argument")
        
        asr_service = JasrASR(model="Qwen3-Omni-30B-A3B-Captioner-AWQ-4bit", api_url=jasr_api_url, api_key=jasr_api_key, system_prompt=jasr_system_prompt)
        service_name = "JASR"
    else:
        raise ValueError(f"Unsupported service type: {service_type}")

    wav = load_audio(input_file)
    if not silence:
        print(f"Loaded wav duration: {len(wav) / WAV_SAMPLE_RATE:.2f}s")

    # Segment wav exceeding 3 minutes
    # TODO: 时长秒数改为配置
    if len(wav) / WAV_SAMPLE_RATE >= 180:
        if not silence:
            print(f"Wav duration is longer than 3 min, initializing Silero VAD model for segmenting...")
        worker_vad_model = load_silero_vad(onnx=True)
        wav_list = process_vad(wav, worker_vad_model, segment_threshold_s=vad_segment_threshold)
        if not silence:
            print(f"Segmenting done, total segments: {len(wav_list)}")
    else:
        wav_list = [(0, len(wav), wav)]

    # Save processed audio to tmp dir
    if not wav_name:
        wav_name = os.path.basename(input_file)
    wav_dir_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{str(uuid.uuid4())[:8]}"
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
            language, recog_text = future.result()
            results.append((idx, recog_text))
            languages.append(language)
            if not silence:
                pbar.update(1)
        if not silence:
            pbar.close()

    # Sort and splice in the original order
    results.sort(key=lambda x: x[0])
    full_text = " ".join(text for _, text in results)
    language = Counter(languages).most_common(1)[0][0]

    if not silence:
        print(f"Detected Language: {language}")
        print(f"Full Transcription: {full_text}")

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

    print(f"Full transcription of \"{input_file}\" from {service_name} API saved to \"{save_file}\"!")

    # Save subtitles to local SRT file
    if args.save_srt:
        subtitles = []
        for idx, result in enumerate(results):
            start_time = wav_list[idx][0] / WAV_SAMPLE_RATE
            end_time = wav_list[idx][1] / WAV_SAMPLE_RATE
            content = result[1]
            subtitles.append(srt.Subtitle(
                index=idx,
                start=timedelta(seconds=start_time),
                end=timedelta(seconds=end_time),
                content=content
            ))
        final_srt_content = srt.compose(subtitles)
        with open(os.path.splitext(save_file)[0] + ".srt", 'w') as f:
            f.write(final_srt_content)
    print(f"SRT subtitles of \"{input_file}\" from {service_name} API saved to \"{os.path.splitext(save_file)[0]}.srt\"!")


if __name__ == '__main__':
    main()
