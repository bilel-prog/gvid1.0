"""
API Request/Response Models
Pydantic schemas for the PDF-to-Video API
"""

from typing import Optional, Literal, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from enum import Enum


class GenerationMode(str, Enum):
    """Video generation modes"""
    SIMPLE = "simple"  # Basic PDF pages + narration
    ADVANCED = "advanced"  # AI-generated slides + images
    TALKING_HEAD = "talking_head"  # Full talking head synthesis


class JobStatus(str, Enum):
    """Job processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class VideoOptions(BaseModel):
    """Optional parameters for video generation"""
    duration_per_slide: float = Field(default=5.0, ge=1.0, le=30.0)
    include_subtitles: bool = Field(default=True)
    subtitle_font_size: int = Field(default=48, ge=20, le=100)
    music_background: bool = Field(default=False)
    background_music_url: Optional[str] = None
    background_music_volume: float = Field(default=0.2, ge=0.0, le=1.0)
    transition_effect: Literal["none", "fade", "slide", "wipe"] = "fade"
    image_search_enabled: bool = Field(default=True)
    max_images_per_section: int = Field(default=3, ge=1, le=10)
    
    @field_validator("background_music_url")
    @classmethod
    def validate_music_url(cls, v, info):
        if info.data.get("music_background") and not v:
            raise ValueError("background_music_url required when music_background is True")
        return v


class VideoGenerationRequest(BaseModel):
    """Request model for video generation"""
    pdf_content: Optional[str] = Field(
        default=None,
        description="Base64 encoded PDF file content"
    )
    pdf_url: Optional[str] = Field(
        default=None,
        description="URL to PDF file (alternative to pdf_content)"
    )
    mode: GenerationMode = Field(
        default=GenerationMode.SIMPLE,
        description="Video generation mode"
    )
    voice_id: Optional[str] = Field(
        default=None,
        description="ElevenLabs voice ID (uses default if not specified)"
    )
    language: str = Field(
        default="en",
        description="Language code (en, es, fr, de, etc.)"
    )
    talking_head_image: Optional[str] = Field(
        default=None,
        description="Base64 encoded image for talking head (required for talking_head mode)"
    )
    talking_head_audio_reference: Optional[str] = Field(
        default=None,
        description="Base64 encoded audio reference for talking head voice cloning"
    )
    options: VideoOptions = Field(default_factory=VideoOptions)
    
    @field_validator("pdf_url")
    @classmethod
    def check_pdf_source(cls, v, info):
        """Ensure at least one PDF source is provided"""
        if not v and not info.data.get("pdf_content"):
            raise ValueError("Either pdf_content or pdf_url must be provided")
        return v
    
    @field_validator("talking_head_image")
    @classmethod
    def validate_talking_head_requirements(cls, v, info):
        """Validate talking head requirements"""
        if info.data.get("mode") == GenerationMode.TALKING_HEAD and not v:
            raise ValueError("talking_head_image required for talking_head mode")
        return v


class VideoGenerationResponse(BaseModel):
    """Response model for video generation request"""
    job_id: str = Field(description="Unique job identifier")
    status: JobStatus = Field(description="Current job status")
    message: str = Field(description="Human-readable status message")
    estimated_time_seconds: Optional[int] = Field(
        default=None,
        description="Estimated time to completion in seconds"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)


class VideoStatusResponse(BaseModel):
    """Response model for job status check"""
    job_id: str
    status: JobStatus
    progress: float = Field(ge=0.0, le=100.0, description="Progress percentage")
    message: str
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    duration_seconds: Optional[float] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class VideoMetadata(BaseModel):
    """Metadata about generated video"""
    job_id: str
    title: str
    duration_seconds: float
    resolution: tuple[int, int]
    fps: int
    file_size_mb: float
    audio_included: bool
    subtitles_included: bool
    mode: GenerationMode
    language: str
    created_at: datetime


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str = Field(description="Error type/code")
    message: str = Field(description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional error details"
    )
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: Literal["healthy", "degraded", "unhealthy"]
    version: str
    api_keys_configured: Dict[str, bool]
    active_jobs: int
    uptime_seconds: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
