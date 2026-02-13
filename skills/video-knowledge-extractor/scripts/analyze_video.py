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
from content_analyzer import generate_analysis_prompt, parse_analysis_response
from document_generator import generate_document, save_document
from index_updater import update_knowledge_base_index
import json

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

        # STEP 4: Analyze content with Claude
        log_info("STEP 4/6: Analyzing content...")

        # Generate analysis prompt
        analysis_prompt = generate_analysis_prompt(transcript, type_result, args.video_path)

        # Save prompt for manual analysis
        prompt_path = os.path.join(temp_dir, 'analysis_prompt.txt')
        with open(prompt_path, 'w', encoding='utf-8') as f:
            f.write(analysis_prompt)

        # Check for existing analysis result
        result_path = os.path.join(temp_dir, 'analysis_result.json')

        if os.path.exists(result_path):
            log_info("Found existing analysis result")
            with open(result_path, 'r', encoding='utf-8') as f:
                analysis_json = f.read()
            analysis = parse_analysis_response(analysis_json)
        else:
            # Request interactive analysis
            print("\n" + "=" * 60)
            print("MANUAL ANALYSIS REQUIRED")
            print("=" * 60)
            print(f"\nAnalysis prompt saved to: {prompt_path}")
            print("\nPlease provide Claude's analysis in JSON format.")
            print("Options:")
            print("  1. Paste JSON directly when prompted")
            print("  2. Save to: " + result_path)
            print("\n" + "=" * 60)

            # Try to read from stdin
            response_input = input("\nPaste Claude's JSON response (or press Enter to read from file): ").strip()

            if response_input:
                # User pasted response
                analysis = parse_analysis_response(response_input)
                # Save for future use
                with open(result_path, 'w', encoding='utf-8') as f:
                    json.dump(analysis, f, ensure_ascii=False, indent=2)
            elif os.path.exists(result_path):
                # Read from file
                log_info("Reading analysis from file...")
                with open(result_path, 'r', encoding='utf-8') as f:
                    analysis_json = f.read()
                analysis = parse_analysis_response(analysis_json)
            else:
                log_error("No analysis provided. Exiting.")
                sys.exit(1)

        # STEP 5: Generate document
        log_info("STEP 5/6: Generating document...")

        # Classify topic
        topic = classify_topic(transcript['text'], config)
        log_info(f"Topic classified as: {topic}")

        # Get knowledge base root
        knowledge_base_root = os.path.expanduser(config['knowledge_base']['root_path'])

        # Generate markdown document
        document = generate_document(
            analysis,
            transcript,
            type_result,
            topic,
            args.video_path,
            knowledge_base_root
        )

        # Determine output path
        document_filename = generate_filename(args.video_path, topic, transcript['text'])
        output_path = os.path.join(knowledge_base_root, document_filename)

        # Save document
        save_document(document, output_path)
        log_info(f"Document saved to: {output_path}")

        # STEP 6: Update knowledge base index
        log_info("STEP 6/6: Updating knowledge base index...")

        # Format duration for index
        duration_sec = transcript.get('duration', 0)
        if duration_sec >= 60:
            minutes = int(duration_sec // 60)
            seconds = int(duration_sec % 60)
            duration_str = f"{minutes}分{seconds}秒"
        else:
            duration_str = f"{duration_sec:.0f}秒"

        # Get all categories
        categories = list(config['knowledge_base']['categories'].keys())

        # Update index
        update_knowledge_base_index(
            knowledge_base_root,
            topic,
            analysis['title'],
            document_filename,
            duration_str,
            categories
        )

        log_info("Knowledge base index updated")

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
