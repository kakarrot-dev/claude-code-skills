# Video Knowledge Extractor

A Python-based tool that extracts knowledge from video files using OpenAI Whisper for transcription and Claude AI for content analysis.

## Features

- Audio extraction from video files using ffmpeg
- Automatic speech-to-text transcription using OpenAI Whisper
- Video type detection (tutorial, interview, presentation, etc.)
- Topic classification and summarization
- Automated knowledge document generation

## Requirements

- Python 3.8 or higher
- ffmpeg (for audio extraction)
- macOS or Linux (Windows support may require manual setup)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd <repository-name>
```

2. Run the setup script:
```bash
chmod +x setup.sh
./setup.sh
```

The setup script will:
- Validate your Python version (3.8+ required)
- Install Python dependencies from requirements.txt
- Check for ffmpeg and install it via Homebrew on macOS (if needed)
- Download the Whisper base model

### Manual Installation (if setup.sh fails)

If the automated setup fails, you can install dependencies manually:

1. Install ffmpeg:
   - macOS: `brew install ffmpeg`
   - Linux: `sudo apt-get install ffmpeg` or `sudo yum install ffmpeg`

2. Install Python dependencies:
```bash
pip3 install -r requirements.txt
```

3. Download Whisper model:
```bash
python3 -c "import whisper; whisper.load_model('base')"
```

## Usage

(Documentation will be added as features are implemented)

## Project Structure

```
.
├── setup.sh              # Automated setup script
├── requirements.txt      # Python dependencies
├── config.yaml          # Configuration file
├── logs/                # Log files directory
└── tmp/                 # Temporary files directory
```

## Dependencies

- openai-whisper: Speech-to-text transcription
- ffmpeg-python: Audio extraction from video files
- PyYAML: Configuration file handling

## License

(Add your license information here)

## Contributing

(Add contribution guidelines here)
