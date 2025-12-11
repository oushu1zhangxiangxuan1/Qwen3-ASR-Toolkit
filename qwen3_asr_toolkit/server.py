from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends, Header
from pydantic import BaseModel
from typing import Optional
import os
import sys
import tempfile
import shutil
from datetime import datetime
from dotenv import load_dotenv

# 导入新的ASR处理函数
from qwen3_asr_toolkit.service import process_asr_transcription
from qwen3_asr_toolkit.logging_config import get_logger, log_exception
from qwen3_asr_toolkit.segments_processor import SegmentsProcessor

# 获取日志记录器
logger = get_logger(__name__)

app = FastAPI(
    title="ASR API Service",
    description="音频转文字服务",
    version="1.0.0"
)

# 加载环境变量配置文件
load_dotenv()

# 默认配置
DEFAULT_CONFIG = {
    "context": "",
    "dashscope_api_key": None,
    "num_threads": 4,
    "vad_segment_threshold": 120,
    "tmp_dir": os.path.join(os.path.expanduser("~"), "asr-cache"),
    "save_srt": True,  # 默认保存SRT
    "silence": True,   # 默认静默模式
    "service_type": "jasr",
    "jasr_api_url": "http://114.67.228.119:6017/v1/chat/completions",
    "jasr_api_key": "19aa4df6-5882-809c-8000-099967893fdc",
    "jasr_system_prompt": "返回音频对应的准确文本，并且不要输出冗余信息。",
    "api_key": None,  # API访问密钥，None表示不启用认证
    "min_speech_duration_ms": 1500,
    "min_silence_duration_ms": 500,
    "max_audio_duration": 180,
    "need_segments": False,
    "llm_url": None,
    "llm_model": None,
    "llm_key": None,
    "app_port":8000,
    "max_api_retry": 2,
    "enable_thumbnail": False,  # 是否启用缩略图功能
    "thumbnail_format": "JPEG",  # 缩略图格式
    "thumbnail_frame_position": 0,  # 缩略图提取帧位置
}
# TODO: need_segments 为true的时候，check llm_url必须要配置

# 从环境变量加载配置，未配置时使用默认值
service_config = {
    "context": os.getenv("ASR_CONTEXT", DEFAULT_CONFIG["context"]),
    "dashscope_api_key": os.getenv("DASHSCOPE_API_KEY", DEFAULT_CONFIG["dashscope_api_key"]),
    "num_threads": int(os.getenv("ASR_NUM_THREADS", DEFAULT_CONFIG["num_threads"])),
    "vad_segment_threshold": int(os.getenv("ASR_VAD_SEGMENT_THRESHOLD", DEFAULT_CONFIG["vad_segment_threshold"])),
    "tmp_dir": os.getenv("ASR_TMP_DIR", DEFAULT_CONFIG["tmp_dir"]),
    "save_srt": os.getenv("ASR_SAVE_SRT", str(DEFAULT_CONFIG["save_srt"])).lower() == "true",
    "silence": os.getenv("ASR_SILENCE", str(DEFAULT_CONFIG["silence"])).lower() == "true",
    "service_type": os.getenv("ASR_SERVICE_TYPE", DEFAULT_CONFIG["service_type"]),
    "jasr_api_url": os.getenv("JASR_API_URL", DEFAULT_CONFIG["jasr_api_url"]),
    "jasr_api_key": os.getenv("JASR_API_KEY", DEFAULT_CONFIG["jasr_api_key"]),
    "jasr_system_prompt": os.getenv("JASR_SYSTEM_PROMPT", DEFAULT_CONFIG["jasr_system_prompt"]),
    "api_key": os.getenv("API_KEY", DEFAULT_CONFIG["api_key"]),
    "min_speech_duration_ms": int(os.getenv("ASR_MIN_SPEECH_DURATION_MS", DEFAULT_CONFIG["min_speech_duration_ms"])),
    "min_silence_duration_ms": int(os.getenv("ASR_MIN_SILENCE_DURATION_MS", DEFAULT_CONFIG["min_silence_duration_ms"])),
    "max_audio_duration": int(os.getenv("ASR_MAX_AUDIO_DURATION", DEFAULT_CONFIG["max_audio_duration"])),
    "need_segments": os.getenv("NEED_SEGMENTS", str(DEFAULT_CONFIG["need_segments"])).lower() == "true",
    "llm_url": os.getenv("LLM_URL", DEFAULT_CONFIG["llm_url"]),
    "llm_model": os.getenv("LLM_MODEL", DEFAULT_CONFIG["llm_model"]),
    "llm_key": os.getenv("LLM_KEY", DEFAULT_CONFIG["llm_key"]),
    "app_port": int(os.getenv("APP_PORT", DEFAULT_CONFIG["app_port"])),
    "max_api_retry": int(os.getenv("MAX_API_RETRY", DEFAULT_CONFIG["max_api_retry"])),
    "enable_thumbnail": os.getenv("ENABLE_THUMBNAIL", str(DEFAULT_CONFIG["enable_thumbnail"])).lower() == "true",
    "thumbnail_format": os.getenv("THUMBNAIL_FORMAT", DEFAULT_CONFIG["thumbnail_format"]),
    "thumbnail_frame_position": int(os.getenv("THUMBNAIL_FRAME_POSITION", DEFAULT_CONFIG["thumbnail_frame_position"]))
}

def validate_and_print_config():
    """验证配置并打印所有参数"""
    logger.info("🔍 正在验证ASR服务配置...")
    logger.info("=" * 50)
    
    # 打印所有配置参数
    logger.info("📋 当前配置参数:")
    for key, value in service_config.items():
        if key in ['dashscope_api_key', 'jasr_api_key'] and value:
            # 对敏感信息进行脱敏处理
            display_value = "***" + str(value)[-4:] if len(str(value)) > 4 else "***"
        else:
            display_value = value
        logger.info(f"  {key}: {display_value}")
    
    logger.info("=" * 50)
    
    # 根据服务类型进行验证
    service_type = service_config["service_type"]
    
    if service_type == "jasr":
        logger.info("🔍 验证JASR服务配置...")
        
        # 检查JASR_API_URL
        if not service_config["jasr_api_url"]:
            logger.error("❌ 错误: JASR_API_URL 未配置")
            logger.info("💡 请设置 JASR_API_URL 环境变量或在 .env 文件中配置")
            return False
        
        # 检查JASR_API_KEY
        if not service_config["jasr_api_key"]:
            logger.warning("⚠️  警告: JASR_API_KEY 未配置")
            logger.info("💡 建议设置 JASR_API_KEY 环境变量或在 .env 文件中配置")
            logger.info("   服务将继续运行，但可能无法正常工作")
        
        logger.info("✅ JASR服务配置验证完成")
        
    elif service_type == "qwen":
        logger.info("🔍 验证Qwen服务配置...")
        
        # 检查DASHSCOPE_API_KEY
        if not service_config["dashscope_api_key"]:
            logger.error("❌ 错误: DASHSCOPE_API_KEY 未配置")
            logger.info("💡 请设置 DASHSCOPE_API_KEY 环境变量或在 .env 文件中配置")
            return False
        
        logger.info("✅ Qwen服务配置验证完成")
        
    else:
        logger.error(f"❌ 错误: 未知的服务类型 '{service_type}'")
        logger.info("💡 支持的服务类型: 'jasr', 'qwen'")
        return False
    
    # 检查临时目录
    tmp_dir = service_config["tmp_dir"]
    if not os.path.exists(tmp_dir):
        try:
            os.makedirs(tmp_dir, exist_ok=True)
            logger.info(f"✅ 临时目录已创建: {tmp_dir}")
        except Exception as e:
            logger.warning(f"⚠️  警告: 无法创建临时目录 {tmp_dir}: {e}")
            logger.info("   将使用系统临时目录")
    
    logger.info("✅ 配置验证完成，服务配置有效")
    return True

# API Key认证依赖函数
async def verify_api_key(x_api_key: str = Header(None)):
    """验证API Key"""
    # 如果未配置API Key，则不启用认证
    if not service_config.get("api_key"):
        return True
    
    # 如果提供了API Key，验证是否匹配
    if not x_api_key:
        logger.warning("⚠️  未提供API Key")
        raise HTTPException(
            status_code=401,
            detail="未提供API Key，请在请求头中添加 X-API-Key"
        )
    
    if x_api_key != service_config["api_key"]:
        logger.warning(f"⚠️  API Key验证失败: {x_api_key[:8]}...")
        raise HTTPException(
            status_code=401,
            detail="无效的API Key"
        )
    
    logger.info("✅ API Key验证成功")
    return True

class ASRResponse(BaseModel):
    txt: str
    srt: str
    
class SRTSegment(BaseModel):
    start_time: str
    end_time: str
    content: str

class Segment(BaseModel):
    start_time: str
    end_time: str
    summary: str
    srt: list[SRTSegment]

class ASRResponseV2(BaseModel):
    txt: str
    srt: str
    summary: str
    segments: list[Segment]
    thumbnail: Optional[str] = None
    warning: Optional[str] = None
    
class ConfigUpdate(BaseModel):
    context: Optional[str] = None
    dashscope_api_key: Optional[str] = None
    num_threads: Optional[int] = None
    vad_segment_threshold: Optional[int] = None
    tmp_dir: Optional[str] = None
    service_type: Optional[str] = "jasr"
    jasr_api_url: Optional[str] = None
    jasr_api_key: Optional[str] = None
    jasr_system_prompt: Optional[str] = None
    need_segments: Optional[bool] = None
    llm_url: Optional[str] = None
    llm_model: Optional[str] = None
    llm_key: Optional[str] = None
    enable_thumbnail: Optional[bool] = None
    thumbnail_format: Optional[str] = None
    thumbnail_frame_position: Optional[int] = None

@app.get("/")
def read_root(
    _: bool = Depends(verify_api_key)
):
    return {"message": "ASR API Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check(
    _: bool = Depends(verify_api_key)
):
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/config", response_model=dict)
def update_config(
    config: ConfigUpdate,
    _: bool = Depends(verify_api_key)
):
    """更新服务配置"""
    for key, value in config.dict(exclude_none=True).items():
        service_config[key] = value
    return {"message": "配置已更新", "config": service_config}

@app.get("/config", response_model=dict)
def get_config(
    _: bool = Depends(verify_api_key)
):
    """获取当前服务配置"""
    # 隐藏敏感信息
    safe_config = service_config.copy()
    if safe_config.get("dashscope_api_key"):
        safe_config["dashscope_api_key"] = "***"
    if safe_config.get("jasr_api_key"):
        safe_config["jasr_api_key"] = "***"
    return safe_config

@app.post("/asr", response_model=ASRResponseV2)
async def process_audio_file(
    file: UploadFile = File(...),
    context: Optional[str] = Form(None),
    vad_segment_threshold: Optional[int] = Form(None),
    service_type: Optional[str] = Form(None),
    jasr_api_url: Optional[str] = Form(None),
    jasr_api_key: Optional[str] = Form(None),
    jasr_system_prompt: Optional[str] = Form(None),
    min_speech_duration_ms: Optional[int] = Form(None),
    min_silence_duration_ms: Optional[int] = Form(None),
    max_audio_duration: Optional[int] = Form(None),
    need_segments: Optional[bool] = Form(None),
    llm_url: Optional[str] = Form(None),
    llm_model: Optional[str] = Form(None),
    llm_key: Optional[str] = Form(None),
    enable_thumbnail: Optional[bool] = Form(None),
    thumbnail_format: Optional[str] = Form(None),
    thumbnail_frame_position: Optional[int] = Form(None),
    _: bool = Depends(verify_api_key)
):
    """
    处理音频文件并返回转录结果
    
    Args:
        file: 音频文件 (支持常见音频格式)
        context: 可选的文本上下文内容
        vad_segment_threshold: VAD分割阈值
        service_type: 服务类型
        jasr_api_url: JASR API地址
        jasr_api_key: JASR API密钥
        jasr_system_prompt: JASR系统提示
        min_speech_duration_ms: 最小语音持续时间(毫秒)
        min_silence_duration_ms: 最小静音持续时间(毫秒)
        max_audio_duration: 最大音频时长(秒)，超过此值将使用VAD分段
        need_segments: 是否需要语义分段
        llm_url: LLM API地址
        llm_model: LLM模型名称
        llm_key: LLM API密钥
        enable_thumbnail: 是否启用缩略图功能
        thumbnail_format: 缩略图格式(JPEG, PNG, WEBP)
        thumbnail_frame_position: 缩略图提取帧位置
    
    Returns:
        {
            "txt": "音频转录全文",
            "srt": "音频转录srt",
            "summary": "全文内容总结",
            "segments": [ // 根据语义分段合并后的结果
                {
                    "start_time": "",
                    "end_time": "",
                    "summary": "本段文本摘要",
                    "srt": [{
                        "start_time": "",
                        "end_time": "",
                        "content": ""
                    }]
                }
            ],
            "thumbnail": "缩略图的base64串",
            "warning": "警告信息"
        }
    """
    if not file:
        raise HTTPException(status_code=400, detail="未提供音频文件")
    
    # 检查文件类型
    allowed_extensions = {'.wav', '.mp3', '.mp4', '.m4a', '.flac', '.ogg', '.aac'}
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        # TODO: 这里为什么没有挡住其他格式文件？
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {file_ext}")
    
    # 确定是否需要语义分段
    should_process_segments = need_segments if need_segments is not None else service_config["need_segments"]
    
    # 创建临时文件
    temp_dir = tempfile.mkdtemp()
    try:
        # 保存上传的文件
        temp_file_path = os.path.join(temp_dir, file.filename)
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            # TODO: 这里是不是和下载重复了？

        # 使用新的处理函数
        try:
            result, input_file = process_asr_transcription(
                input_file=temp_file_path,
                context=context or service_config["context"],
                dashscope_api_key=service_config["dashscope_api_key"],
                num_threads=service_config["num_threads"],
                vad_segment_threshold=vad_segment_threshold or service_config["vad_segment_threshold"],
                tmp_dir=service_config["tmp_dir"],
                save_srt=service_config["save_srt"],
                silence=service_config["silence"],
                service_type=service_type or service_config["service_type"],
                jasr_api_url=jasr_api_url or service_config["jasr_api_url"],
                jasr_api_key=jasr_api_key or service_config["jasr_api_key"],
                jasr_system_prompt=jasr_system_prompt or service_config["jasr_system_prompt"],
                min_speech_duration_ms=min_speech_duration_ms or service_config["min_speech_duration_ms"],
                min_silence_duration_ms=min_silence_duration_ms or service_config["min_silence_duration_ms"],
                max_audio_duration=max_audio_duration or service_config["max_audio_duration"],
                max_api_retry=service_config["max_api_retry"]
            )
            
            # 读取结果文件
            txt_content = ""
            srt_content = ""        
            # 处理缩略图
            thumbnail = None
            warning = None
            # 语义分段和全文总结
            summary = ""
            segments = []
            
            if os.path.exists(result["save_file"]):
                with open(result["save_file"], 'r', encoding='utf-8') as f:
                    txt_content = f.read()
            
            if "srt_file" in result and os.path.exists(result["srt_file"]):
                with open(result["srt_file"], 'r', encoding='utf-8') as f:
                    srt_content = f.read()
            
            if not txt_content and not srt_content:
                raise HTTPException(status_code=500, detail="ASR处理未生成结果文件")
            
            if not srt_content:
                warning = "从您的音视频文件中未识别出有语义的人声片段"
                return ASRResponseV2(
                    txt=txt_content,
                    srt=srt_content,
                    summary=summary,
                    segments=segments,
                    thumbnail=thumbnail,
                    warning=warning
                )

            # 处理语义分段和全文总结
            if should_process_segments and srt_content:
                try:
                    processor = SegmentsProcessor(
                        llm_url=llm_url or service_config["llm_url"],
                        llm_model=llm_model or service_config["llm_model"],
                        llm_key=llm_key or service_config["llm_key"]
                    )
                    summary, segments = processor.process_segments(srt_content)
                except Exception as e:
                    logger.warning(f"语义分段处理失败: {e}")
                    summary = ""
                    segments = []
            
            # 处理缩略图
            should_extract_thumbnail = enable_thumbnail if enable_thumbnail is not None else service_config["enable_thumbnail"]
            
            if should_extract_thumbnail:
                try:
                    from qwen3_asr_toolkit.thumbnail_extractor import extract_video_thumbnail
                    
                    # 检查是否为视频文件
                    filename = os.path.basename(input_file)
                    file_ext = os.path.splitext(filename)[1].lower()
                    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.m4v', '.3gp', '.webm'}
                    
                    if file_ext in video_extensions:
                        thumbnail_format = thumbnail_format or service_config["thumbnail_format"]
                        frame_position = thumbnail_frame_position or service_config["thumbnail_frame_position"]

                        try:       
                            thumbnail = extract_video_thumbnail(
                                video_path=input_file,
                                frame_position=frame_position,
                                image_format=thumbnail_format
                            )
                            if thumbnail is None:
                                warning = "缩略图提取失败"
                        except Exception as e:
                            warning = f"缩略图提取失败: {str(e)}"
                    else:
                        warning = f"文件格式 {file_ext} 不支持缩略图提取"
                        
                except Exception as e:
                    logger.warning(f"缩略图处理失败: {e}")
                    warning = f"缩略图处理失败: {str(e)}"
            
                return ASRResponseV2(
                    txt=txt_content,
                    srt=srt_content,
                    summary=summary,
                    segments=segments,
                    thumbnail=thumbnail,
                    warning=warning
                )
            
        except Exception as e:
            log_exception(logger, e, "ASR处理失败")
            raise HTTPException(status_code=500, detail=f"ASR处理失败: {str(e)}")
        
    finally:
        # 清理临时文件
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

@app.post("/asr/url", response_model=ASRResponseV2)
async def process_audio_url(
    url: str = Form(...),
    context: Optional[str] = Form(None),
    vad_segment_threshold: Optional[int] = Form(None),
    service_type: Optional[str] = Form(None),
    jasr_api_url: Optional[str] = Form(None),
    jasr_api_key: Optional[str] = Form(None),
    jasr_system_prompt: Optional[str] = Form(None),
    min_speech_duration_ms: Optional[int] = Form(None),
    min_silence_duration_ms: Optional[int] = Form(None),
    max_audio_duration: Optional[int] = Form(None),
    need_segments: Optional[bool] = Form(None),
    llm_url: Optional[str] = Form(None),
    llm_model: Optional[str] = Form(None),
    llm_key: Optional[str] = Form(None),
    enable_thumbnail: Optional[bool] = Form(None),
    thumbnail_format: Optional[str] = Form(None),
    thumbnail_frame_position: Optional[int] = Form(None),
    _: bool = Depends(verify_api_key)
):
    """
    处理音频URL并返回转录结果
    
    Args:
        url: 音频文件URL
        context: 可选的文本上下文内容
        vad_segment_threshold: VAD分割阈值
        service_type: 服务类型
        jasr_api_url: JASR API地址
        jasr_api_key: JASR API密钥
        jasr_system_prompt: JASR系统提示
        min_speech_duration_ms: 最小语音持续时间(毫秒)
        min_silence_duration_ms: 最小静音持续时间(毫秒)
        max_audio_duration: 最大音频时长(秒)，超过此值将使用VAD分段
        need_segments: 是否需要语义分段
        llm_url: LLM API地址
        llm_model: LLM模型名称
        llm_key: LLM API密钥
        enable_thumbnail: 是否启用缩略图功能
        thumbnail_format: 缩略图格式(JPEG, PNG, WEBP)
        thumbnail_frame_position: 缩略图提取帧位置
    
    Returns:
        {
            "txt": "音频转录全文",
            "srt": "音频转录srt",
            "summary": "全文内容总结",
            "segments": [ // 根据语义分段合并后的结果
                {
                    "start_time": "",
                    "end_time": "",
                    "summary": "本段文本摘要",
                    "srt": [{
                        "start_time": "",
                        "end_time": "",
                        "content": ""
                    }]
                }
            ],
            "thumbnail": "缩略图的base64串",
            "warning": "警告信息"
        }
    """
    if not url:
        raise HTTPException(status_code=400, detail="未提供音频URL")

    # 确定是否需要语义分段
    should_process_segments = need_segments if need_segments is not None else service_config["need_segments"]

    try:
        # 使用新的处理函数
        result, input_file = process_asr_transcription(
            input_file=url,
            context=context or service_config["context"],
            dashscope_api_key=service_config["dashscope_api_key"],
            num_threads=service_config["num_threads"],
            vad_segment_threshold=vad_segment_threshold or service_config["vad_segment_threshold"],
            tmp_dir=service_config["tmp_dir"],
            save_srt=service_config["save_srt"],
            silence=service_config["silence"],
            service_type=service_type or service_config["service_type"],
            jasr_api_url=jasr_api_url or service_config["jasr_api_url"],
            jasr_api_key=jasr_api_key or service_config["jasr_api_key"],
            jasr_system_prompt=jasr_system_prompt or service_config["jasr_system_prompt"],
            min_speech_duration_ms=min_speech_duration_ms or service_config["min_speech_duration_ms"],
            min_silence_duration_ms=min_silence_duration_ms or service_config["min_silence_duration_ms"],
            max_audio_duration=max_audio_duration or service_config["max_audio_duration"],
            max_api_retry=service_config["max_api_retry"]
        )
        
        # 读取结果文件
        txt_content = ""
        srt_content = ""
        # 处理缩略图
        thumbnail = None
        warning = None
        # 语义分段和全文总结
        summary = ""
        segments = []
        
        if os.path.exists(result["save_file"]):
            with open(result["save_file"], 'r', encoding='utf-8') as f:
                txt_content = f.read()
        
        if "srt_file" in result and os.path.exists(result["srt_file"]):
            with open(result["srt_file"], 'r', encoding='utf-8') as f:
                srt_content = f.read()
        
        if not txt_content and not srt_content:
            raise HTTPException(status_code=500, detail="ASR处理未生成结果文件")
        
        if not srt_content:
            warning = "从您的音视频文件中未识别出有语义的人声片段"
            return ASRResponseV2(
                txt=txt_content,
                srt=srt_content,
                summary=summary,
                segments=segments,
                thumbnail=thumbnail,
                warning=warning
            )

        # 处理语义分段和全文总结
        logger.info(f"should_process_segments: {should_process_segments}")
        if should_process_segments and srt_content:
            try:
                processor = SegmentsProcessor(
                    llm_url=llm_url or service_config["llm_url"],
                    llm_model=llm_model or service_config["llm_model"],
                    llm_key=llm_key or service_config["llm_key"]
                )
                summary, segments = processor.process_segments(srt_content)
            except Exception as e:
                logger.warning(f"语义分段处理失败: {e}")
                summary = ""
                segments = []

        # 处理缩略图
        should_extract_thumbnail = enable_thumbnail if enable_thumbnail is not None else service_config["enable_thumbnail"]
        
        if should_extract_thumbnail:
            try:
                from qwen3_asr_toolkit.thumbnail_extractor import extract_video_thumbnail
                
                # 检查是否为视频文件
                filename = os.path.basename(input_file)
                file_ext = os.path.splitext(filename)[1].lower()
                video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.m4v', '.3gp', '.webm'}
                
                if file_ext in video_extensions:
                    thumbnail_format = thumbnail_format or service_config["thumbnail_format"]
                    frame_position = thumbnail_frame_position or service_config["thumbnail_frame_position"]

                    try:       
                        thumbnail = extract_video_thumbnail(
                            video_path=input_file,
                            frame_position=frame_position,
                            image_format=thumbnail_format
                        )
                        if thumbnail is None:
                            warning = "缩略图提取失败"
                    except Exception as e:
                        warning = f"缩略图提取失败: {str(e)}"
                else:
                    warning = f"文件格式 {file_ext} 不支持缩略图提取"
                    
            except Exception as e:
                logger.warning(f"缩略图处理失败: {e}")
                warning = f"缩略图处理失败: {str(e)}"
        
        return ASRResponseV2(
            txt=txt_content,
            srt=srt_content,
            summary=summary,
            segments=segments,
            thumbnail=thumbnail,
            warning=warning
        )
        
    except Exception as e:
        log_exception(logger, e, "ASR处理失败")
        raise HTTPException(status_code=500, detail=f"ASR处理失败: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    
    # 启动前验证配置
    if not validate_and_print_config():
        logger.error("\n❌ 配置验证失败，服务启动终止")
        sys.exit(1)
    
    logger.info("\n🚀 正在启动ASR API服务...")
    logger.info(f"📡 服务地址: http://0.0.0.0:{service_config['app_port']}")
    logger.info(f"📖 API文档: http://0.0.0.0:{service_config['app_port']}/docs")
    logger.info("=" * 50)
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=service_config["app_port"])
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"\n❌ 服务启动失败: {e}")
        sys.exit(1)