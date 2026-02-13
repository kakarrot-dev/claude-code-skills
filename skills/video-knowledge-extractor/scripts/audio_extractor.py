"""Audio extraction from video files using ffmpeg"""

import subprocess
import os
from utils import log_info, log_error, ensure_dir

def check_video_has_audio(video_path: str) -> bool:
    """
    Check if video file has audio track

    Args:
        video_path: Path to video file

    Returns:
        True if video has audio, False otherwise
    """
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'a:0',
            '-show_entries', 'stream=codec_type',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            video_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.stdout.strip() == 'audio'

    except Exception as e:
        log_error(f"Failed to check audio track: {e}")
        return False

def extract_audio(video_path: str, output_path: str = None) -> str:
    """
    Extract audio from video file

    Args:
        video_path: Path to input video
        output_path: Path for output audio (optional)

    Returns:
        Path to extracted audio file

    Raises:
        FileNotFoundError: If video file not found
        RuntimeError: If extraction fails
    """
    # Validate input
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    # Check for audio track
    if not check_video_has_audio(video_path):
        raise RuntimeError("Video does not contain audio track")

    # Generate output path if not provided
    if output_path is None:
        temp_dir = "/tmp/video_knowledge_extractor"
        ensure_dir(temp_dir)
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        output_path = os.path.join(temp_dir, f"{video_name}.wav")

    log_info(f"🎙️  Extracting audio from: {os.path.basename(video_path)}")

    try:
        # ffmpeg command: extract audio as WAV, 16kHz, mono
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vn',  # No video
            '-acodec', 'pcm_s16le',  # PCM 16-bit
            '-ar', '16000',  # 16kHz sample rate
            '-ac', '1',  # Mono
            '-y',  # Overwrite output file
            output_path
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes timeout
        )

        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {result.stderr}")

        # Check output file exists and has size
        if not os.path.exists(output_path):
            raise RuntimeError("Output audio file was not created")

        audio_size = os.path.getsize(output_path)
        if audio_size == 0:
            raise RuntimeError("Output audio file is empty")

        log_info(f"✅ Audio extracted: {audio_size / 1024 / 1024:.1f} MB")
        return output_path

    except subprocess.TimeoutExpired:
        raise RuntimeError("Audio extraction timed out (5 minutes)")
    except Exception as e:
        log_error(f"Audio extraction failed: {e}")
        raise
