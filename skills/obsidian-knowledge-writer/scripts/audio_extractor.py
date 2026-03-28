"""Audio extraction from video files using ffmpeg"""

import subprocess
from subprocess import TimeoutExpired
import os
from utils import log_info, log_error, log_warning, ensure_dir, load_config

# Module-level config cache
_config = None

def _get_config():
    """Get cached config or load it"""
    global _config
    if _config is None:
        _config = load_config()
    return _config

def check_ffmpeg_installed() -> bool:
    """Check if ffmpeg and ffprobe are installed and available"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True, timeout=5)
        subprocess.run(['ffprobe', '-version'], capture_output=True, check=True, timeout=5)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, TimeoutExpired):
        return False

def check_video_has_audio(video_path: str) -> bool:
    """
    Check if video file has audio track

    Args:
        video_path: Path to video file

    Returns:
        True if video has audio, False otherwise
    """
    if not check_ffmpeg_installed():
        log_error("ffmpeg/ffprobe not found in PATH")
        return False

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

    except (subprocess.CalledProcessError, FileNotFoundError, TimeoutExpired) as e:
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
    if not video_path:
        raise ValueError("video_path cannot be empty")
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")
    if not os.path.isfile(video_path):
        raise ValueError(f"Path is not a file: {video_path}")

    # Check ffmpeg availability
    if not check_ffmpeg_installed():
        raise RuntimeError("ffmpeg/ffprobe not found in PATH")

    # Check for audio track
    if not check_video_has_audio(video_path):
        raise RuntimeError("Video does not contain audio track")

    # Generate output path if not provided
    if output_path is None:
        config = load_config()
        temp_dir = os.path.expanduser(config['file']['temp_dir'])
        ensure_dir(temp_dir)
        video_name = os.path.splitext(os.path.basename(video_path))[0]
        output_path = os.path.join(temp_dir, f"{video_name}.wav")

    log_info(f"Extracting audio from: {os.path.basename(video_path)}")

    try:
        # Get config for audio settings
        config = _get_config()

        # ffmpeg command: extract audio as WAV with configured settings
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vn',  # No video
            '-acodec', 'pcm_s16le',  # PCM 16-bit
            '-ar', str(config['audio']['sample_rate']),  # From config
            '-ac', str(config['audio']['channels']),      # From config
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

        log_info(f"Audio extracted: {audio_size / 1024 / 1024:.1f} MB")
        return output_path

    except subprocess.TimeoutExpired:
        raise RuntimeError("Audio extraction timed out (5 minutes)")
    except Exception as e:
        # Cleanup partial file on failure
        if output_path and os.path.exists(output_path):
            try:
                os.remove(output_path)
                log_warning(f"Cleaned up partial file: {output_path}")
            except Exception:
                pass  # Ignore cleanup errors
        log_error(f"Audio extraction failed: {e}")
        raise
