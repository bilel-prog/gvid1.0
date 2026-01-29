# Contributing to PDF-to-Video Converter

Thank you for your interest in contributing! This document outlines the process and guidelines for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person
- Help others learn and grow

## How to Contribute

### Reporting Bugs

Before creating a bug report, check existing issues to avoid duplicates.

When reporting a bug, include:
- Clear, descriptive title
- Detailed description of the issue
- Steps to reproduce
- Expected behavior
- Actual behavior
- System information (OS, Python version, FFmpeg version)
- Error messages and stack traces
- Screenshots if applicable

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues.

When suggesting an enhancement, include:
- Clear, descriptive title
- Detailed description of the feature
- Use cases and benefits
- Possible implementation approach
- Examples of similar functionality elsewhere

### Pull Requests

**Process:**
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add or update tests as needed
5. Update documentation if necessary
6. Commit with clear messages (`git commit -m 'Add amazing feature'`)
7. Push to your fork
8. Open a Pull Request against `main` branch

**Pull Request Guidelines:**
- Provide a clear description of changes
- Reference related issues
- Include test results
- Ensure all tests pass locally
- Update README if adding features
- Follow existing code style and conventions

## Development Setup

### 1. Clone Repository
```bash
git clone https://github.com/KHB19/gvid1.0.git
cd gvid1.0
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Development Tools
```bash
pip install pytest pytest-cov black flake8 mypy
```

### 5. Run Tests
```bash
python quickstart.py
pytest
```

## Code Standards

### Style Guide
- Follow PEP 8 guidelines
- Use 4-space indentation
- Maximum line length: 100 characters
- Use descriptive variable names

### Formatting
```bash
# Format code with Black
black src/ convert_pdf.py quickstart.py

# Check code style
flake8 src/ convert_pdf.py quickstart.py

# Type checking
mypy src/
```

### Documentation
- Add docstrings to all functions and classes
- Use Google-style docstrings
- Include type hints
- Document complex logic with comments

### Example Docstring
```python
def convert_pdf_to_video(pdf_path: str, output_path: str, duration: int = 600) -> str:
    """
    Convert a PDF document to a video with AI-generated narration.
    
    Args:
        pdf_path: Path to the input PDF file
        output_path: Directory for the output video file
        duration: Total video duration in seconds (default: 600)
    
    Returns:
        Path to the generated video file
    
    Raises:
        FileNotFoundError: If PDF file does not exist
        ValueError: If duration is less than 60 seconds
    """
    pass
```

## Testing

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_pdf_processor.py

# Run specific test
pytest tests/test_pdf_processor.py::test_extract_text
```

### Writing Tests
- Use pytest framework
- Test one thing per test function
- Use descriptive test names
- Include docstrings
- Mock external API calls

### Example Test
```python
import pytest
from src.core.pdf_processor import PDFProcessor

def test_extract_text_from_valid_pdf():
    """Test extracting text from a valid PDF file."""
    processor = PDFProcessor()
    result = processor.extract_text_and_images("test.pdf")
    
    assert result is not None
    assert "text" in result
    assert isinstance(result["text"], str)
    assert len(result["text"]) > 0

def test_extract_text_from_missing_pdf():
    """Test that missing PDF raises FileNotFoundError."""
    processor = PDFProcessor()
    
    with pytest.raises(FileNotFoundError):
        processor.extract_text_and_images("nonexistent.pdf")
```

## Commit Guidelines

### Commit Message Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test additions or changes
- `chore`: Build and tool changes

### Examples
```
feat(video-composer): Add support for custom transition effects
fix(pdf-processor): Handle corrupted PDF files gracefully
docs(readme): Update installation instructions for macOS
test(audio-generator): Add comprehensive test coverage for TTS
```

## Documentation

### Update README
When adding features, update the README with:
- Feature description
- Configuration options
- Usage examples
- Performance impact

### API Documentation
- Update docstrings in code
- Add examples to API endpoints
- Document request/response formats
- Include error codes

### Changelog
Add entry to CHANGELOG.md describing your changes:
```markdown
### Version X.X.X (Date)

#### Added
- New feature description

#### Fixed
- Bug fix description

#### Changed
- Breaking changes or significant modifications
```

## Branches

- `main`: Stable release branch
- `develop`: Development branch (if used)
- `feature/*`: Feature branches (e.g., `feature/new-llm-provider`)
- `fix/*`: Bug fix branches (e.g., `fix/video-encoding-issue`)
- `docs/*`: Documentation branches (e.g., `docs/api-guide`)

## Review Process

### Before Submitting
- [ ] Code follows style guidelines
- [ ] Tests are written and passing
- [ ] Documentation is updated
- [ ] Commit messages are clear
- [ ] No breaking changes without discussion

### During Review
- Respond to feedback constructively
- Make requested changes in new commits
- Ask for clarification if needed
- Engage in discussions respectfully

### Approval
Pull Requests require:
- Approval from at least one maintainer
- All tests passing
- No merge conflicts
- Updated documentation

## Project Structure

```
gvid1.0/
├── src/
│   ├── api/              # REST API server
│   ├── core/             # Core functionality
│   ├── models/           # Data models
│   └── utils/            # Utility functions
├── tests/                # Test suite (create if needed)
├── convert_pdf.py        # Main converter script
├── quickstart.py         # Test and validation
├── requirements.txt      # Dependencies
├── LICENSE               # MIT License
├── README.md            # Project documentation
└── CONTRIBUTING.md      # This file
```

## Areas for Contribution

### High Priority
- Multi-language support
- Web-based user interface
- Docker containerization
- Performance optimizations

### Medium Priority
- Additional video effects
- Custom theme support
- Batch processing improvements
- Cloud storage integration

### Documentation
- Tutorial videos
- Usage examples
- Troubleshooting guides
- Configuration guides

## Questions?

- Open an issue for discussion
- Check existing documentation
- Review closed issues for answers
- Contact maintainers respectfully

## Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Credited in release notes
- Acknowledged in README

Thank you for contributing to making PDF-to-Video Converter better!
