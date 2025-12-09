#!/usr/bin/env python3
"""
缩略图功能测试脚本
"""

import os
import sys
import tempfile
from qwen3_asr_toolkit.thumbnail_extractor import extract_video_thumbnail

def test_thumbnail_extraction():
    """测试缩略图提取功能"""
    print("🧪 开始测试缩略图提取功能...")
    
    # 检查是否有测试视频文件
    test_video = "test_video.mp4"
    if not os.path.exists(test_video):
        print("⚠️  未找到测试视频文件 test_video.mp4")
        print("💡 请创建一个测试视频文件或提供现有视频文件路径")
        return
    
    try:
        # 测试缩略图提取
        thumbnail = extract_video_thumbnail(
            video_path=test_video,
            frame_position=0,
            image_format='JPEG',
            max_height=280,
            max_width=280
        )
        
        if thumbnail:
            print("✅ 缩略图提取成功！")
            print(f"📊 缩略图大小: {len(thumbnail)} 字符")
            print(f"🔍 缩略图前缀: {thumbnail[:50]}...")
            return True
        else:
            print("❌ 缩略图提取失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

def test_video_detection():
    """测试视频格式检测"""
    print("\n🧪 开始测试视频格式检测...")
    
    from qwen3_asr_toolkit.thumbnail_extractor import ThumbnailExtractor
    
    extractor = ThumbnailExtractor()
    
    test_cases = [
        ("video.mp4", True),
        ("audio.mp3", False),
        ("movie.avi", True),
        ("song.wav", False),
        ("clip.MOV", True),
        ("document.txt", False),
    ]
    
    all_passed = True
    for filename, expected in test_cases:
        result = extractor.is_video_file(filename)
        status = "✅" if result == expected else "❌"
        print(f"{status} {filename}: {result} (期望: {expected})")
        if result != expected:
            all_passed = False
    
    return all_passed

if __name__ == "__main__":
    print("🚀 缩略图功能测试开始")
    
    # 测试视频格式检测
    video_test_passed = test_video_detection()
    
    # 测试缩略图提取
    thumbnail_test_passed = test_thumbnail_extraction()
    
    print("\n📋 测试结果总结:")
    print(f"视频格式检测: {'✅ 通过' if video_test_passed else '❌ 失败'}")
    print(f"缩略图提取: {'✅ 通过' if thumbnail_test_passed else '❌ 失败'}")
    
    if video_test_passed and thumbnail_test_passed:
        print("🎉 所有测试通过！")
        sys.exit(0)
    else:
        print("⚠️  部分测试失败")
        sys.exit(1)