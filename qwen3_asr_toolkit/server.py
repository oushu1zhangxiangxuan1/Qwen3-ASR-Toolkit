from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import os
import tempfile
import shutil
from datetime import datetime
import requests

# 导入新的ASR处理函数
from service import process_asr_transcription

app = FastAPI(
    title="ASR API Service",
    description="音频转文字服务",
    version="1.0.0"
)

# TODO: 通过配置文件初始化
# 全局配置变量
service_config = {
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
    "jasr_system_prompt": "返回音频对应的准确文本，并且不要输出冗余信息。"
}

class ASRResponse(BaseModel):
    txt: str
    srt: str
    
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

@app.get("/")
def read_root():
    return {"message": "ASR API Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/config", response_model=dict)
def update_config(config: ConfigUpdate):
    """更新服务配置"""
    for key, value in config.dict(exclude_none=True).items():
        service_config[key] = value
    return {"message": "配置已更新", "config": service_config}

@app.get("/config", response_model=dict)
def get_config():
    """获取当前服务配置"""
    # 隐藏敏感信息
    safe_config = service_config.copy()
    if safe_config.get("dashscope_api_key"):
        safe_config["dashscope_api_key"] = "***"
    if safe_config.get("jasr_api_key"):
        safe_config["jasr_api_key"] = "***"
    return safe_config

@app.post("/asr", response_model=ASRResponse)
async def process_audio_file(
    file: UploadFile = File(...),
    context: Optional[str] = Form(None)
):
    """
    处理音频文件并返回转录结果
    
    Args:
        file: 音频文件 (支持常见音频格式)
        context: 可选的文本上下文内容
    
    Returns:
        {
            "txt": "转录文本内容",
            "srt": "SRT字幕格式内容"
        }
    """
    if not file:
        raise HTTPException(status_code=400, detail="未提供音频文件")
    
    # 检查文件类型
    allowed_extensions = {'.wav', '.mp3', '.mp4', '.m4a', '.flac', '.ogg', '.aac'}
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {file_ext}")
    
    # 创建临时文件
    temp_dir = tempfile.mkdtemp()
    try:
        # 保存上传的文件
        temp_file_path = os.path.join(temp_dir, file.filename)
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 使用新的处理函数
        try:
            result = process_asr_transcription(
                input_file=temp_file_path,
                context=context or service_config["context"],
                dashscope_api_key=service_config["dashscope_api_key"],
                num_threads=service_config["num_threads"],
                vad_segment_threshold=service_config["vad_segment_threshold"],
                tmp_dir=service_config["tmp_dir"],
                save_srt=service_config["save_srt"],
                silence=service_config["silence"],
                service_type=service_config["service_type"],
                jasr_api_url=service_config["jasr_api_url"],
                jasr_api_key=service_config["jasr_api_key"],
                jasr_system_prompt=service_config["jasr_system_prompt"]
            )
            
            # 读取结果文件
            txt_content = ""
            srt_content = ""
            
            if os.path.exists(result["save_file"]):
                with open(result["save_file"], 'r', encoding='utf-8') as f:
                    txt_content = f.read()
            
            if "srt_file" in result and os.path.exists(result["srt_file"]):
                with open(result["srt_file"], 'r', encoding='utf-8') as f:
                    srt_content = f.read()
            
            if not txt_content and not srt_content:
                raise HTTPException(status_code=500, detail="ASR处理未生成结果文件")
            
            return ASRResponse(txt=txt_content, srt=srt_content)
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"ASR处理失败: {str(e)}")
        
    finally:
        # 清理临时文件
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

@app.post("/asr/url", response_model=ASRResponse)
async def process_audio_url(
    url: str = Form(...),
    context: Optional[str] = Form(None)
):
    """
    处理音频URL并返回转录结果
    
    Args:
        url: 音频文件URL
        context: 可选的文本上下文内容
    
    Returns:
        {
            "txt": "转录文本内容",
            "srt": "SRT字幕格式内容"
        }
    """
    if not url:
        raise HTTPException(status_code=400, detail="未提供音频URL")

    try:
        # 使用新的处理函数
        result = process_asr_transcription(
            input_file=url,
            context=context or service_config["context"],
            dashscope_api_key=service_config["dashscope_api_key"],
            num_threads=service_config["num_threads"],
            vad_segment_threshold=service_config["vad_segment_threshold"],
            tmp_dir=service_config["tmp_dir"],
            save_srt=service_config["save_srt"],
            silence=service_config["silence"],
            service_type=service_config["service_type"],
            jasr_api_url=service_config["jasr_api_url"],
            jasr_api_key=service_config["jasr_api_key"],
            jasr_system_prompt=service_config["jasr_system_prompt"]
        )
        
        # 读取结果文件
        txt_content = ""
        srt_content = ""
        
        if os.path.exists(result["save_file"]):
            with open(result["save_file"], 'r', encoding='utf-8') as f:
                txt_content = f.read()
        
        if "srt_file" in result and os.path.exists(result["srt_file"]):
            with open(result["srt_file"], 'r', encoding='utf-8') as f:
                srt_content = f.read()
        
        if not txt_content and not srt_content:
            raise HTTPException(status_code=500, detail="ASR处理未生成结果文件")
        
        return ASRResponse(txt=txt_content, srt=srt_content)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ASR处理失败: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)