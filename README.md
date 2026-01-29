# PDF-to-Video Converter

A production-ready Python application for converting PDF documents into dynamic video presentations with AI-generated narration and professional video composition.

## Overview

PDF-to-Video Converter automates the process of transforming static PDF documents into engaging video content through:
- Intelligent PDF extraction and rendering
- Contextual narration generation using multiple LLM providers
- Professional audio synthesis via Edge TTS and alternative providers
- Adaptive video composition with cross-platform codec support
- RESTful API for programmatic integration

## Features

- **PDF Processing** - Extract text and images from PDF documents using PyMuPDF
- **AI Script Generation** - LLM-powered content analysis (OpenAI, Groq, Google Gemini)
- **Voice Synthesis** - Edge TTS (free), ElevenLabs, and custom TTS provider support
- **Video Composition** - Frame-based assembly with MoviePy and FFmpeg integration
- **REST API** - FastAPI server with async job processing and real-time status tracking
- **Cross-Platform** - Windows, Linux, and macOS support with proper codec compatibility
- **Configurable** - Environment-based settings for resolution, FPS, and LLM selection

## System Requirements

### Minimum
- Python 3.11 or higher
- 4GB RAM
- 2GB disk space for output files
- FFmpeg 8.0+ installed and in system PATH

### Recommended
- Python 3.11.9+
- 8GB+ RAM
- SSD for faster processing
- 10GB+ free disk space for batch processing

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/KHB19/gvid1.0.git
cd gvid1.0
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg

**Windows (Chocolatey):**
```bash
choco install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS (Homebrew):**
```bash
brew install ffmpeg
```

### 5. Configure Environment

Copy the example environment file and add API keys:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```env
OPENAI_API_KEY=your-key-here
GROQ_API_KEY=your-key-here
GOOGLE_API_KEY=your-key-here

DEFAULT_LLM_MODEL=gpt-3.5-turbo
VIDEO_OUTPUT_RESOLUTION=(1920, 1080)
VIDEO_FPS=24
```

## Quick Start

### Command-Line Usage

Convert a PDF to video in one command:

```bash
python convert_pdf.py
```

Default configuration converts `C:\Users\KHB19\Downloads\delete.pdf` to a 10-minute MP4 video.

### REST API Server

Start the FastAPI server:

```bash
python src/api/main.py
```

Server will run on `http://localhost:8000`

Interactive API documentation: `http://localhost:8000/docs`

### Python Integration

```python
from pathlib import Path
from src.core.pdf_processor import PDFProcessor
from src.core.audio_generator import AudioGenerator, TTSProvider
from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip

# Extract PDF content
processor = PDFProcessor()
result = processor.extract_text_and_images("document.pdf")
text = result.get("text", "")

# Generate audio from text
audio_gen = AudioGenerator(provider=TTSProvider.EDGE_TTS)
audio_path = audio_gen.generate_audio(text)

# Render PDF pages
pages = processor.render_all_pages(
    Path("document.pdf"),
    Path("output/pages")
)

# Create video
clips = [ImageClip(str(page)).set_duration(5) for page in pages]
video = concatenate_videoclips(clips)
video = video.set_audio(AudioFileClip(str(audio_path)))
video.write_videofile("output.mp4", fps=24)
```

## Project Structure

```
gvid1.0/
├── src/
│   ├── api/                    # FastAPI application
│   │   ├── main.py            # REST API server
│   │   └── schemas.py         # Request/response models
│   ├── core/                   # Core functionality
│   │   ├── pdf_processor.py    # PDF extraction and rendering
│   │   ├── script_generator.py # AI-powered script generation
│   │   ├── audio_generator.py  # TTS audio synthesis
│   │   ├── video_composer.py   # Video frame composition
│   │   └── visual_creator.py   # Visual element enhancement
│   ├── models/                 # Data models and providers
│   │   └── llm_provider.py     # LLM provider implementations
│   └── utils/                  # Utility functions
│       └── config.py           # Configuration management
├── convert_pdf.py              # Standalone PDF-to-video converter
├── quickstart.py               # Test and validation suite
├── requirements.txt            # Python dependencies
├── .env.example               # Example environment configuration
└── README.md                  # This file
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | - | OpenAI API key for GPT models |
| `GROQ_API_KEY` | - | Groq API key for fast inference |
| `GOOGLE_API_KEY` | - | Google API key for Gemini |
| `DEFAULT_LLM_MODEL` | gpt-3.5-turbo | Default language model for script generation |
| `VIDEO_OUTPUT_RESOLUTION` | (1920, 1080) | Output video resolution in pixels |
| `VIDEO_FPS` | 24 | Video frame rate |
| `TEMP_DIR` | ./tmp | Temporary files directory |
| `OUTPUT_DIR` | ./output | Output video directory |

### Supported LLM Providers

- **OpenAI**: gpt-4, gpt-3.5-turbo, gpt-4-turbo (API key required)
- **Groq**: llama2-70b, mixtral-8x7b (fast, free tier available)
- **Google Gemini**: gemini-pro (API key required)

### Supported Audio Providers

- **Edge TTS**: Microsoft Edge text-to-speech (free, no API key)
- **ElevenLabs**: Premium voice quality (requires API key)
- **System TTS**: Platform-dependent, limited customization

## Testing

Run the comprehensive test suite:

```bash
python quickstart.py
```

Validates:
- PDF extraction and image rendering
- Script generation from content
- Audio synthesis and quality
- Video composition and encoding

## Development

### Building from Source

1. Create virtual environment
2. Install development dependencies
3. Run tests to verify setup
4. Modify source as needed

### API Endpoints

When running `python src/api/main.py`:

- `GET /health` - Server health check
- `POST /convert` - Submit PDF for conversion
- `GET /jobs/{job_id}` - Get job status
- `GET /download/{job_id}` - Download completed video
- `GET /docs` - Interactive Swagger UI documentation

## Performance Benchmarks

Reference system: Intel i7, 8GB RAM, SSD storage

| Operation | Duration | Notes |
|-----------|----------|-------|
| PDF extraction (20 pages) | 2-5 seconds | Includes rendering |
| Script generation | 10-30 seconds | Depends on LLM API |
| Audio synthesis (2 min) | 5-15 seconds | Edge TTS typically faster |
| Video composition | 30-120 seconds | FFmpeg encoding |
| Total end-to-end (20 pages) | 2-3 minutes | Complete pipeline |

## Known Limitations

1. Video codec compatibility may require re-encoding for certain players
2. Complex layered PDFs may lose some visual fidelity
3. Currently optimized for English content
4. Audio duration automatically scales to video length
5. Free-tier APIs have rate limiting and quota restrictions

## Troubleshooting

### FFmpeg Not Found
Verify FFmpeg installation and system PATH:
```bash
ffmpeg -version
```

### Video Playback Issues
Output uses MPEG4 codec for maximum Windows compatibility. If playback fails:
- Try VLC media player (handles more codecs)
- Install K-Lite Codec Pack on Windows
- Check Windows Media Feature Pack availability

### Memory Errors
- Reduce PDF size (process under 100 pages)
- Lower video resolution to 1280x720
- Increase available system RAM
- Process files sequentially rather than in batch

### API Key Errors
- Verify keys are correctly set in `.env`
- Check API quotas and usage limits
- Ensure keys have appropriate permissions
- Test API access independently

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome. Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

Areas for contribution:
- Additional LLM provider integrations
- Custom video effects and transitions
- Multi-language support
- Performance optimizations
- Documentation improvements

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation and FAQ
- Review the quickstart guide for setup help

## Changelog

### Version 1.0.0 (January 2026)
- Initial stable release
- PDF extraction and processing
- Multi-provider LLM support
- Edge TTS audio synthesis
- FastAPI REST server
- Cross-platform video encoding
- Comprehensive documentation

## Roadmap

Planned features for future releases:
- Web-based user interface
- Docker containerization
- Batch PDF processing
- Custom voice profiles
- Advanced video effects library
- Cloud storage integration
- Multi-language narration
- GPU acceleration support

## Authors and Contributors

**Initial Development**: PDF-to-Video Project Team (2026)

## Acknowledgments

- MoviePy for video composition and editing
- PyMuPDF for PDF extraction capabilities
- FastAPI for REST framework
- FFmpeg for video encoding
- Microsoft Edge TTS for free text-to-speech
