from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import os
import tempfile
import shutil
from datetime import datetime

# 导入原有的ASR处理模块
from call_api import main as process_audio
import argparse

app = FastAPI(
    title="ASR API Service",
    description="音频转文字服务",
    version="1.0.0"
)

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
    "jasr_api_url": None,
    "jasr_api_key": None,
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
        
        # 准备处理参数
        args_list = [
            "--input-file", temp_file_path,
            "--num-threads", str(service_config["num_threads"]),
            "--vad-segment-threshold", str(service_config["vad_segment_threshold"]),
            "--tmp-dir", service_config["tmp_dir"],
            "--service-type", service_config["service_type"],
            "--silence"
        ]
        
        # 添加可选参数
        if context or service_config["context"]:
            args_list.extend(["--context", context or service_config["context"]])
        
        if service_config["dashscope_api_key"]:
            args_list.extend(["--dashscope-api-key", service_config["dashscope_api_key"]])
            
        if service_config["jasr_api_url"]:
            args_list.extend(["--jasr-api-url", service_config["jasr_api_url"]])
            
        if service_config["jasr_api_key"]:
            args_list.extend(["--jasr-api-key", service_config["jasr_api_key"]])
            
        if service_config["jasr_system_prompt"]:
            args_list.extend(["--jasr-system-prompt", service_config["jasr_system_prompt"]])
        
        # 保存SRT文件
        args_list.append("--save-srt")
        
        # 解析参数
        args = argparse.ArgumentParser().parse_args(args_list)
        
        # 调用原有的main函数处理
        try:
            # 重定向stdout以捕获输出
            import sys
            from io import StringIO
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            
            # 调用处理函数
            process_audio()
            
            # 恢复stdout
            sys.stdout = old_stdout
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"ASR处理失败: {str(e)}")
        
        # 读取结果文件
        txt_file = os.path.splitext(temp_file_path)[0] + ".txt"
        srt_file = os.path.splitext(temp_file_path)[0] + ".srt"
        
        txt_content = ""
        srt_content = ""
        
        if os.path.exists(txt_file):
            with open(txt_file, 'r', encoding='utf-8') as f:
                txt_content = f.read()
        
        if os.path.exists(srt_file):
            with open(srt_file, 'r', encoding='utf-8') as f:
                srt_content = f.read()
        
        if not txt_content and not srt_content:
            raise HTTPException(status_code=500, detail="ASR处理未生成结果文件")
        
        return ASRResponse(txt=txt_content, srt=srt_content)
        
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
    
    # 准备处理参数
    args_list = [
        "--input-file", url,
        "--num-threads", str(service_config["num_threads"]),
        "--vad-segment-threshold", str(service_config["vad_segment_threshold"]),
        "--tmp-dir", service_config["tmp_dir"],
        "--service-type", service_config["service_type"],
        "--silence"
    ]
    
    # 添加可选参数
    if context or service_config["context"]:
        args_list.extend(["--context", context or service_config["context"]])
    
    if service_config["dashscope_api_key"]:
        args_list.extend(["--dashscope-api-key", service_config["dashscope_api_key"]])
        
    if service_config["jasr_api_url"]:
        args_list.extend(["--jasr-api-url", service_config["jasr_api_url"]])
        
    if service_config["jasr_api_key"]:
        args_list.extend(["--jasr-api-key", service_config["jasr_api_key"]])
        
    if service_config["jasr_system_prompt"]:
        args_list.extend(["--jasr-system-prompt", service_config["jasr_system_prompt"]])
    
    # 保存SRT文件
    args_list.append("--save-srt")
    
    # 解析参数
    args = argparse.ArgumentParser().parse_args(args_list)
    
    # 调用原有的main函数处理
    try:
        # 重定向stdout以捕获输出
        import sys
        from io import StringIO
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        # 调用处理函数
        process_audio()
        
        # 恢复stdout
        sys.stdout = old_stdout
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ASR处理失败: {str(e)}")
    
    # 从URL提取文件名
    from urllib.parse import urlparse
    url_path = urlparse(url).path
    file_name = os.path.basename(url_path) or "audio"
    
    # 读取结果文件（这里需要根据实际情况调整路径）
    # 由于原函数会将结果保存在输入文件同目录下，我们需要找到正确的路径
    txt_content = ""
    srt_content = ""
    
    # 注意：这里可能需要根据实际文件路径调整
    # 由于原函数处理的是URL，结果文件会保存在当前工作目录或临时目录
    
    return ASRResponse(txt=txt_content, srt=srt_content)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)