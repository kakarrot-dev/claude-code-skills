#!/usr/bin/env python3
"""
文件工具函数
提供文件格式检测、路径处理等通用功能
"""
import mimetypes
from pathlib import Path
from typing import Optional


def detect_file_format(file_path: Path) -> str:
    """
    检测文件实际格式

    Returns:
        文件扩展名（如 '.png', '.jpg', '.mp4'）
    """
    if not file_path.exists():
        return ""

    # 读取文件头
    with open(file_path, 'rb') as f:
        header = f.read(12)

    # 图片格式
    if header[:8] == b'\x89PNG\r\n\x1a\n':
        return '.png'
    elif header[:2] == b'\xff\xd8':
        return '.jpg'
    elif header[:4] == b'RIFF' and header[8:12] == b'WEBP':
        return '.webp'
    elif header[:2] == b'BM':
        return '.bmp'
    elif header[:3] == b'GIF':
        return '.gif'

    # 视频格式
    elif header[4:12] == b'ftypmp42' or header[4:12] == b'ftypisom':
        return '.mp4'
    elif header[:4] == b'\x1aE\xdf\xa3':
        return '.webm'

    # 音频格式
    elif header[:3] == b'ID3' or header[:2] == b'\xff\xfb':
        return '.mp3'
    elif header[:4] == b'RIFF' and header[8:12] == b'WAVE':
        return '.wav'

    # 文档格式
    elif header[:4] == b'%PDF':
        return '.pdf'
    elif header[:2] == b'PK':
        return '.zip'  # 也可能是 docx, xlsx 等

    return file_path.suffix


def ensure_correct_extension(file_path: Path) -> Path:
    """
    检测文件实际格式并修正扩展名

    Returns:
        修正后的路径
    """
    actual_ext = detect_file_format(file_path)
    if actual_ext and file_path.suffix != actual_ext:
        new_path = file_path.with_suffix(actual_ext)
        file_path.rename(new_path)
        return new_path
    return file_path


def safe_filename(name: str, max_length: int = 255) -> str:
    """
    生成安全的文件名（移除特殊字符）
    """
    # 移除不安全字符
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        name = name.replace(char, '_')

    # 限制长度
    if len(name) > max_length:
        name = name[:max_length]

    return name


def get_mime_type(file_path: Path) -> Optional[str]:
    """获取文件 MIME 类型"""
    mime_type, _ = mimetypes.guess_type(str(file_path))
    return mime_type
