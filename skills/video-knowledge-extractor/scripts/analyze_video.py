#!/usr/bin/env python3
"""
Main script for video knowledge extraction

Usage:
    python3 analyze_video.py <video_path> [--author <author_name>]
"""

import sys
import os
import argparse
from pathlib import Path

# Add scripts directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import (
    log_info, log_error, log_warning,
    load_config, ensure_dir, get_timestamp, get_date
)
from audio_extractor import extract_audio
from transcriber import transcribe_audio, save_transcript
from type_detector import detect_video_type
from classifier import classify_topic, generate_filename

def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Extract knowledge from video files'
    )
    parser.add_argument(
        'video_path',
        help='Path to video file'
    )
    parser.add_argument(
        '--author',
        help='Video author name (optional)'
    )
    parser.add_argument(
        '--model',
        default='base',
        choices=['tiny', 'base', 'small', 'medium', 'large'],
        help='Whisper model to use (default: base)'
    )
    parser.add_argument(
        '--language',
        help='Force language (zh/en), default: auto-detect'
    )

    return parser.parse_args()

def main():
    """Main execution flow"""
    args = parse_args()

    # Validate video file
    if not os.path.exists(args.video_path):
        log_error(f"Video file not found: {args.video_path}")
        sys.exit(1)

    print("=" * 60)
    print("Video Knowledge Extractor")
    print("=" * 60)

    video_filename = os.path.basename(args.video_path)
    log_info(f"Processing video: {video_filename}")

    try:
        # Load configuration
        config = load_config()

        # Override config with command line args
        if args.model:
            config['whisper']['model'] = args.model
        if args.language:
            config['whisper']['language'] = args.language

        # STEP 1: Extract audio
        log_info("STEP 1/6: Extracting audio...")
        audio_path = extract_audio(args.video_path)

        # STEP 2: Transcribe audio
        log_info("STEP 2/6: Transcribing audio...")
        transcript = transcribe_audio(audio_path, config)

        # Save transcript to temp file
        temp_dir = os.path.expanduser(config['file']['temp_dir'])
        ensure_dir(temp_dir)
        transcript_path = os.path.join(temp_dir, 'transcript.json')
        save_transcript(transcript, transcript_path)

        # STEP 3: Detect video type
        log_info("STEP 3/6: Detecting video type...")
        type_result = detect_video_type(transcript['text'])

        # STEP 4: Analyze content (will be implemented next)
        log_info("STEP 4/6: Analyzing content...")
        log_warning("Content analysis not yet implemented - placeholder")

        # STEP 5: Generate document (will be implemented next)
        log_info("STEP 5/6: Generating document...")
        log_warning("Document generation not yet implemented - placeholder")

        # STEP 6: Save and classify (will be implemented next)
        log_info("STEP 6/6: Saving to knowledge base...")
        log_warning("Knowledge base save not yet implemented - placeholder")

        # Cleanup
        if not config['file']['keep_temp_files']:
            if os.path.exists(audio_path):
                os.remove(audio_path)
            log_info("Temporary files cleaned up")

        print("=" * 60)
        print("Processing complete!")
        print("=" * 60)

    except Exception as e:
        log_error(f"Processing failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
