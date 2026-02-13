"""Audio transcription using OpenAI Whisper"""

import whisper
import os
import json
from utils import log_info, log_error, log_warning, load_config

def detect_language(audio_path: str, model_name: str = "base") -> dict:
    """
    Detect language of audio file

    Args:
        audio_path: Path to audio file
        model_name: Whisper model to use

    Returns:
        dict with 'language' and 'confidence'
    """
    try:
        log_info("Detecting audio language...")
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

    except Exception as e:
        log_error(f"Language detection failed: {e}")
        # Default to Chinese
        return {"language": "zh", "confidence": 0.0}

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
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Load config
    if config is None:
        config = load_config()

    whisper_config = config.get('whisper', {})
    model_name = whisper_config.get('model', 'base')
    language = whisper_config.get('language', 'auto')
    task = whisper_config.get('task', 'transcribe')

    log_info(f"Starting Whisper transcription (model: {model_name})...")

    try:
        # Load model
        model = whisper.load_model(model_name)

        # Detect language if auto
        detected_lang = None
        if language == 'auto':
            lang_result = detect_language(audio_path, model_name)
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
            "duration": result.get('segments', [{}])[-1].get('end', 0) if result.get('segments') else 0
        }

        log_info(f"Transcription complete ({len(transcript['text'])} characters)")

        # Check quality
        if len(transcript['text']) < 50:
            log_warning("Transcription is very short, audio quality may be low")

        return transcript

    except Exception as e:
        log_error(f"Transcription failed: {e}")
        raise

def save_transcript(transcript: dict, output_path: str) -> None:
    """Save transcript to JSON file"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(transcript, f, ensure_ascii=False, indent=2)
    log_info(f"Transcript saved to: {output_path}")
