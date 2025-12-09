"""
缩略图提取工具模块
用于从视频文件中提取缩略图并转换为base64格式
"""

import os
import base64
import io
from typing import Optional, Tuple
from PIL import Image
import cv2
import logging

logger = logging.getLogger(__name__)

class ThumbnailExtractor:
    """视频缩略图提取器"""
    
    # 支持的视频格式
    VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.m4v', '.3gp', '.webm'}
    
    # 支持的图片格式
    IMAGE_FORMATS = {
        'JPEG': 'JPEG',
        'PNG': 'PNG',
        'WEBP': 'WEBP'
    }
    
    def __init__(self, max_height: int = 280, max_width: int = 280):
        """
        初始化缩略图提取器
        
        Args:
            max_height: 缩略图最大高度
            max_width: 缩略图最大宽度
        """
        self.max_height = max_height
        self.max_width = max_width
    
    def is_video_file(self, file_path: str) -> bool:
        """判断文件是否为视频文件"""
        if not file_path:
            return False
        
        file_ext = os.path.splitext(file_path)[1].lower()
        return file_ext in self.VIDEO_EXTENSIONS
    
    def extract_thumbnail(
        self, 
        video_path: str, 
        frame_position: int = 0,
        image_format: str = 'JPEG',
        quality: int = 85
    ) -> Optional[str]:
        """从视频中提取缩略图"""
        try:
            if not self.is_video_file(video_path):
                logger.warning(f"文件不是视频格式: {video_path}")
                return None
            
            if not os.path.exists(video_path):
                logger.error(f"视频文件不存在: {video_path}")
                return None
            
            # 打开视频文件
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                logger.error(f"无法打开视频文件: {video_path}")
                return None
            
            # 获取视频总帧数
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if total_frames <= 0:
                logger.error(f"视频文件无有效帧: {video_path}")
                cap.release()
                return None
            
            # 确保帧位置在有效范围内
            frame_position = max(0, min(frame_position, total_frames - 1))
            
            # 设置帧位置
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_position)
            
            # 读取帧
            ret, frame = cap.read()
            cap.release()
            
            if not ret or frame is None:
                logger.error(f"无法读取视频帧: {video_path}")
                return None
            
            # 转换颜色空间（BGR -> RGB）
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 创建PIL图像
            pil_image = Image.fromarray(frame_rgb)
            
            # 调整图片大小，保持长宽比
            pil_image = self._resize_image(pil_image)
            
            # 转换为base64
            return self._image_to_base64(pil_image, image_format, quality)
            
        except Exception as e:
            logger.error(f"提取缩略图失败: {str(e)}")
            return None
    
    def _resize_image(self, image: Image.Image) -> Image.Image:
        """调整图片大小，保持长宽比"""
        width, height = image.size
        
        # 计算缩放比例
        width_ratio = self.max_width / width
        height_ratio = self.max_height / height
        
        # 使用较小的比例，保持长宽比
        scale_ratio = min(width_ratio, height_ratio, 1.0)
        
        # 计算新尺寸
        new_width = int(width * scale_ratio)
        new_height = int(height * scale_ratio)
        
        # 调整大小
        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    def _image_to_base64(
        self, 
        image: Image.Image, 
        image_format: str = 'JPEG',
        quality: int = 85
    ) -> str:
        """将图片转换为base64编码"""
        if image_format.upper() not in self.IMAGE_FORMATS:
            image_format = 'JPEG'
        
        buffer = io.BytesIO()
        
        save_kwargs = {'format': image_format.upper()}
        if image_format.upper() == 'JPEG':
            save_kwargs['quality'] = quality
            save_kwargs['optimize'] = True
        
        image.save(buffer, **save_kwargs)
        image_bytes = buffer.getvalue()
        
        base64_data = base64.b64encode(image_bytes).decode('utf-8')
        mime_type = f"image/{image_format.lower()}"
        return f"data:{mime_type};base64,{base64_data}"

# 全局实例
thumbnail_extractor = ThumbnailExtractor()

def extract_video_thumbnail(
    video_path: str,
    frame_position: int = 0,
    image_format: str = 'JPEG',
    max_height: int = 280,
    max_width: int = 280
) -> Optional[str]:
    """便捷的缩略图提取函数"""
    extractor = ThumbnailExtractor(max_height=max_height, max_width=max_width)
    return extractor.extract_thumbnail(
        video_path=video_path,
        frame_position=frame_position,
        image_format=image_format
    )