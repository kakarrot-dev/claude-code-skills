"""Audio transcription using OpenAI Whisper"""

# Standard library
import json
import os

# Third-party
import whisper

# Local
from utils import log_info, log_error, log_warning, load_config, traditional_to_simplified

# Constants
MIN_TRANSCRIPT_LENGTH = 50  # Minimum characters for quality check

def detect_language(audio_path: str, model_name: str = "base", model=None) -> dict:
    """
    Detect language of audio file

    Args:
        audio_path: Path to audio file (first 30 seconds analyzed)
        model_name: Whisper model to use
        model: Pre-loaded Whisper model (optional)

    Returns:
        dict with 'language' and 'confidence'

    Raises:
        FileNotFoundError: If audio file does not exist
        RuntimeError: If language detection fails
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    try:
        log_info("Detecting audio language...")
        if model is None:
            model = whisper.load_model(model_name)

        # Load first 30 seconds
        audio = whisper.load_audio(audio_path, sr=16000)
        audio = whisper.pad_or_trim(audio)

        # Detect language
        mel = whisper.log_mel_spectrogram(audio).to(model.device)
        _, probs = model.detect_language(mel)

        detected_lang = max(probs, key=probs.get)
        confidence = probs[detected_lang]

        log_info(f"Detected language: {detected_lang} (confidence: {confidence:.2f})")

        return {
            "language": detected_lang,
            "confidence": float(confidence)
        }

    except FileNotFoundError:
        raise
    except Exception as e:
        log_error(f"Language detection failed: {e}")
        raise RuntimeError(f"Language detection failed: {e}")

def transcribe_audio(audio_path: str, config: dict = None) -> dict:
    """
    Transcribe audio file using Whisper

    Args:
        audio_path: Path to audio file
        config: Configuration dict (optional)

    Returns:
        dict with transcription results:
            - language: detected language
            - text: full transcript
            - segments: list of timed segments
            - duration: audio duration

    Raises:
        ValueError: If inputs are invalid
        FileNotFoundError: If audio file does not exist
        RuntimeError: If transcription fails
    """
    # Validate inputs
    if not audio_path:
        raise ValueError("audio_path cannot be empty")
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    if not os.path.isfile(audio_path):
        raise ValueError(f"Path is not a file: {audio_path}")

    # Load config
    if config is None:
        config = load_config()

    whisper_config = config.get('whisper', {})
    if not whisper_config:
        log_warning("Whisper config not found, using defaults")
        whisper_config = {}

    model_name = whisper_config.get('model', 'base')
    if model_name not in ['tiny', 'base', 'small', 'medium', 'large']:
        log_warning(f"Invalid model name '{model_name}', using 'base'")
        model_name = 'base'

    language = whisper_config.get('language', 'auto')
    task = whisper_config.get('task', 'transcribe')

    log_info(f"Starting Whisper transcription (model: {model_name})...")

    try:
        # Load model
        model = whisper.load_model(model_name)

        # Detect language if auto
        detected_lang = None
        if language == 'auto':
            lang_result = detect_language(audio_path, model_name, model=model)
            detected_lang = lang_result['language']
        else:
            detected_lang = language

        log_info(f"Transcribing in {detected_lang}...")

        # Transcribe
        result = model.transcribe(
            audio_path,
            language=detected_lang,
            task=task,
            temperature=whisper_config.get('temperature', 0.0),
            beam_size=whisper_config.get('beam_size', 5),
            best_of=whisper_config.get('best_of', 5),
            initial_prompt=whisper_config.get('initial_prompt', '')
        )

        transcript = {
            "language": detected_lang,
            "text": result['text'].strip(),
            "segments": [
                {
                    "id": seg['id'],
                    "start": seg['start'],
                    "end": seg['end'],
                    "text": seg['text'].strip()
                }
                for seg in result.get('segments', [])
            ],
            "duration": result['segments'][-1]['end'] if result.get('segments') else 0
        }

        log_info(f"Transcription complete ({len(transcript['text'])} characters)")

        # Check quality
        if len(transcript['text']) < MIN_TRANSCRIPT_LENGTH:
            log_warning("Transcription is very short, audio quality may be low")

        # Convert traditional Chinese to simplified (if language is Chinese)
        if detected_lang and detected_lang.startswith('zh'):
            log_info("Converting traditional Chinese to simplified...")
            transcript['text'] = traditional_to_simplified(transcript['text'])
            for segment in transcript['segments']:
                segment['text'] = traditional_to_simplified(segment['text'])

        return transcript

    except Exception as e:
        log_error(f"Transcription failed: {e}")
        raise

def save_transcript(transcript: dict, output_path: str) -> None:
    """Save transcript to JSON file

    Args:
        transcript: Transcript dict with language, text, segments, duration
        output_path: Path for output JSON file

    Returns:
        None

    Raises:
        ValueError: If transcript is invalid or output_path is empty
        OSError: If file cannot be written
    """
    if not transcript:
        raise ValueError("transcript cannot be empty")
    if not output_path:
        raise ValueError("output_path cannot be empty")
    if not isinstance(transcript, dict):
        raise ValueError("transcript must be a dictionary")

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(transcript, f, ensure_ascii=False, indent=2)
        log_info(f"Transcript saved to: {output_path}")
    except (OSError, IOError) as e:
        log_error(f"Failed to save transcript: {e}")
        raise
