# Changelog

All notable changes to this project will be documented in this file. The format is based on Keep a Changelog, and this project adheres to Semantic Versioning.

## [1.0.0] - 2026-01-20

### Initial Release

Initial stable release of PDF-to-Video Converter with core functionality.

#### Added
- PDF extraction and text content analysis
- Image extraction from PDF documents
- Multi-page PDF rendering with PyMuPDF
- AI-powered script generation with LLM support
  - OpenAI GPT models (GPT-4, GPT-3.5-turbo)
  - Google Gemini models
  - Groq fast inference models
- Text-to-speech audio synthesis
  - Microsoft Edge TTS (free, no API key required)
  - ElevenLabs integration for premium voices
- Video composition with MoviePy
  - Frame-based video assembly
  - Audio synchronization
  - Automatic duration calculation
- Cross-platform video codec support
  - MPEG4 codec for maximum compatibility
  - Automatic re-encoding with FFmpeg
  - Resolution and aspect ratio scaling
- FastAPI REST server for programmatic access
  - JSON request/response endpoints
  - Async job processing and tracking
  - Real-time status monitoring
  - File download endpoints
- Command-line interface
  - Standalone PDF-to-video converter
  - Batch processing support
  - Configuration options
- Comprehensive documentation
  - Installation guide
  - Quick start tutorial
  - Configuration reference
  - API endpoint documentation
  - Troubleshooting guide
- Test suite (quickstart.py)
  - PDF processing validation
  - Script generation verification
  - Audio synthesis testing
  - End-to-end conversion tests

#### Configuration
- Environment-based configuration system
- Support for multiple LLM providers
- Customizable video output resolution and frame rate
- Configurable temporary and output directories
- API server host and port settings

#### Performance
- Typical end-to-end conversion time: 2-3 minutes (20-page PDF)
- Video file size optimization with MPEG4 encoding
- Efficient PDF rendering with configurable DPI
- Asynchronous API request handling

#### Known Limitations
- English language content primarily
- PDF layout complexity may affect rendering
- Audio duration automatically scales to video length
- Free-tier API rate limits and quotas apply
- Windows Media Player requires specific codec configuration

### Technical Details
- Python 3.11+ compatibility
- Dependencies: MoviePy 1.0.3, PyMuPDF 1.24.0, FastAPI 0.115.0, Pydantic 2.10.6, NumPy 2.4.1
- External requirements: FFmpeg 8.0+
- Cross-platform support: Windows, Linux, macOS

---

## Unreleased (Development)

### Planned Features
- Web-based user interface with drag-and-drop PDF upload
- Docker containerization for easy deployment
- Multi-language narration support
- GPU acceleration for faster video encoding
- Custom video effects and transitions library
- Cloud storage integration (AWS S3, Google Cloud Storage)
- Advanced scheduling for batch processing
- User authentication and job management
- Email notifications for completed conversions
- S3-compatible video hosting
- Analytics dashboard for usage tracking
- Multiple output format support (MP4, WebM, MOV)
- Watermark and branding options
- Advanced audio processing (background music, sound effects)
- Subtitle generation and formatting
- Live preview during video generation

### Bug Fixes
- Improvements to PDF parsing for complex documents
- Better error handling for malformed PDFs
- Enhanced codec compatibility checks

### Performance
- Lazy loading of PDF pages
- Memory optimization for large files
- Parallel audio generation for faster processing
- Streaming video output capability

### Documentation
- Video tutorials for all features
- Architecture and design documentation
- API client libraries for Python and Node.js
- Migration guides from alternative solutions

---

## Version History

### Notes
- Versions follow Semantic Versioning (MAJOR.MINOR.PATCH)
- Latest stable version: 1.0.0
- Development version: Available on main branch

### Support
- 1.0.x: Current stable release with maintenance support
- Pre-1.0.0: No longer actively supported

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.

---

## License

All changes and versions are covered under the MIT License. See [LICENSE](LICENSE) file for details.
