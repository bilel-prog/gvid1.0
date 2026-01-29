"""
Configuration Management for PDF-to-Video System
Handles environment variables, API keys, and system settings
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LLMConfig(BaseModel):
    """LLM API Configuration"""
    openai_api_key: Optional[str] = Field(default=None)
    groq_api_key: Optional[str] = Field(default=None)
    gemini_api_key: Optional[str] = Field(default=None)
    google_api_key: Optional[str] = Field(default=None)
    default_model: str = Field(default="gpt-4")
    temperature: float = Field(default=0.7)
    max_tokens: int = Field(default=2000)


class TTSConfig(BaseModel):
    """Text-to-Speech Configuration"""
    elevenlabs_api_key: Optional[str] = Field(default=None)
    default_voice_id: str = Field(default="21m00Tcm4TlvDq8ikWAM")  # Rachel
    model: str = Field(default="eleven_multilingual_v2")
    stability: float = Field(default=0.5)
    similarity_boost: float = Field(default=0.75)


class ImageConfig(BaseModel):
    """Image Provider Configuration"""
    unsplash_access_key: Optional[str] = Field(default=None)
    unsplash_secret_key: Optional[str] = Field(default=None)
    images_per_query: int = Field(default=10)
    orientation: str = Field(default="landscape")


class VideoConfig(BaseModel):
    """Video Generation Configuration"""
    fps: int = Field(default=30)
    resolution: tuple = Field(default=(1920, 1080))
    codec: str = Field(default="libx264")
    audio_codec: str = Field(default="aac")
    bitrate: str = Field(default="5000k")
    default_slide_duration: float = Field(default=5.0)


class SystemConfig(BaseModel):
    """System-wide Configuration"""
    base_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent.parent)
    temp_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent.parent / "temp")
    output_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent.parent / "output")
    max_pdf_size_mb: int = Field(default=50)
    max_concurrent_jobs: int = Field(default=5)
    job_timeout_seconds: int = Field(default=600)
    cleanup_temp_files: bool = Field(default=True)


class AppConfig(BaseModel):
    """Main Application Configuration"""
    llm: LLMConfig = Field(default_factory=LLMConfig)
    tts: TTSConfig = Field(default_factory=TTSConfig)
    image: ImageConfig = Field(default_factory=ImageConfig)
    video: VideoConfig = Field(default_factory=VideoConfig)
    system: SystemConfig = Field(default_factory=SystemConfig)

    class Config:
        arbitrary_types_allowed = True


def load_config() -> AppConfig:
    """Load configuration from environment variables"""
    
    # LLM Configuration
    llm_config = LLMConfig(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        groq_api_key=os.getenv("GROQ_API_KEY"),
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        default_model=os.getenv("DEFAULT_LLM_MODEL", "gpt-4"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
        max_tokens=int(os.getenv("LLM_MAX_TOKENS", "2000"))
    )
    
    # TTS Configuration
    tts_config = TTSConfig(
        elevenlabs_api_key=os.getenv("ELEVENLABS_API_KEY"),
        default_voice_id=os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"),
        model=os.getenv("ELEVENLABS_MODEL", "eleven_multilingual_v2")
    )
    
    # Image Configuration
    image_config = ImageConfig(
        unsplash_access_key=os.getenv("UNSPLASH_ACCESS_KEY"),
        unsplash_secret_key=os.getenv("UNSPLASH_SECRET_KEY")
    )
    
    # Video Configuration
    video_config = VideoConfig(
        fps=int(os.getenv("VIDEO_FPS", "30")),
        default_slide_duration=float(os.getenv("DEFAULT_SLIDE_DURATION", "5.0"))
    )
    
    # System Configuration
    system_config = SystemConfig()
    
    # Ensure directories exist
    system_config.temp_dir.mkdir(parents=True, exist_ok=True)
    system_config.output_dir.mkdir(parents=True, exist_ok=True)
    
    return AppConfig(
        llm=llm_config,
        tts=tts_config,
        image=image_config,
        video=video_config,
        system=system_config
    )


# Global configuration instance
config = load_config()


def get_config() -> AppConfig:
    """Get the global configuration instance"""
    return config


def validate_api_keys() -> dict:
    """Validate that required API keys are present"""
    validation = {
        "llm_available": any([
            config.llm.openai_api_key,
            config.llm.groq_api_key,
            config.llm.gemini_api_key
        ]),
        "tts_available": config.tts.elevenlabs_api_key is not None,
        "image_available": config.image.unsplash_access_key is not None,
        "google_embeddings_available": config.llm.google_api_key is not None
    }
    
    return validation


def get_missing_keys() -> list:
    """Get list of missing API keys"""
    validation = validate_api_keys()
    missing = []
    
    if not validation["llm_available"]:
        missing.append("LLM API (OpenAI, GROQ, or Gemini)")
    if not validation["tts_available"]:
        missing.append("ElevenLabs API")
    if not validation["image_available"]:
        missing.append("Unsplash API")
    if not validation["google_embeddings_available"]:
        missing.append("Google API (for embeddings)")
    
    return missing
