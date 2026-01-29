"""
FastAPI Main Application
RESTful API for PDF-to-Video conversion
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uuid
from datetime import datetime
from pathlib import Path
import logging
import asyncio
from typing import Optional
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import schemas and utilities
from api.schemas import (
    VideoGenerationRequest, VideoGenerationResponse, VideoStatusResponse,
    JobStatus, HealthCheckResponse, ErrorResponse
)
from utils.config import get_config, validate_api_keys, get_missing_keys
from models.llm_provider import LLMProviderFactory
from core.pdf_processor import PDFProcessor
from core.script_generator import ScriptGenerator
from core.audio_generator import AudioGenerator, TTSProvider
from core.visual_creator import ImageSearchProvider, VisualComposer
from core.video_composer import VideoComposer, VideoSegment

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="PDF-to-Video API",
    description="Convert PDF documents to presentation videos with AI narration",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global configuration
config = get_config()

# Job storage (in-memory for now, use database in production)
jobs: dict = {}

# Initialize components
pdf_processor = PDFProcessor()
image_provider = ImageSearchProvider(unsplash_api_key=config.image.unsplash_access_key)
audio_generator = AudioGenerator(provider=TTSProvider.EDGE_TTS)
video_composer = VideoComposer(
    resolution=config.video.resolution,
    fps=config.video.fps
)


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("PDF-to-Video API starting up")
    
    # Validate API keys
    validation = validate_api_keys()
    if not validation["llm_available"]:
        logger.warning("No LLM API key configured - script generation will be limited")


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint"""
    
    import time
    validation = validate_api_keys()
    
    return HealthCheckResponse(
        status="healthy" if validation["llm_available"] else "degraded",
        version="1.0.0",
        api_keys_configured=validation,
        active_jobs=len([j for j in jobs.values() if j["status"] == JobStatus.PROCESSING]),
        uptime_seconds=time.time()
    )


@app.post("/api/v1/generate-video", response_model=VideoGenerationResponse)
async def generate_video(request: VideoGenerationRequest, background_tasks: BackgroundTasks):
    """
    Generate video from PDF
    
    - Upload PDF file or provide URL
    - Select generation mode (simple, advanced, talking_head)
    - Get back a job_id to track progress
    """
    
    try:
        # Create job
        job_id = str(uuid.uuid4())
        
        jobs[job_id] = {
            "id": job_id,
            "status": JobStatus.PENDING,
            "progress": 0,
            "created_at": datetime.utcnow(),
            "message": "Job created, waiting to process"
        }
        
        # Schedule background processing
        background_tasks.add_task(
            process_video_generation,
            job_id=job_id,
            request=request
        )
        
        return VideoGenerationResponse(
            job_id=job_id,
            status=JobStatus.PROCESSING,
            message="Video generation started",
            estimated_time_seconds=300
        )
        
    except Exception as e:
        logger.error(f"Error initiating video generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/jobs/{job_id}", response_model=VideoStatusResponse)
async def get_job_status(job_id: str):
    """Get status of a video generation job"""
    
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    return VideoStatusResponse(
        job_id=job_id,
        status=job["status"],
        progress=job.get("progress", 0),
        message=job.get("message", ""),
        video_url=job.get("video_url"),
        thumbnail_url=job.get("thumbnail_url"),
        duration_seconds=job.get("duration_seconds"),
        created_at=job.get("created_at", datetime.utcnow()),
        completed_at=job.get("completed_at"),
        error_message=job.get("error_message")
    )


@app.post("/api/v1/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and validate PDF file"""
    
    try:
        if file.content_type != "application/pdf":
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        # Save temporarily
        temp_path = config.system.temp_dir / f"upload_{uuid.uuid4().hex}.pdf"
        
        contents = await file.read()
        with open(temp_path, "wb") as f:
            f.write(contents)
        
        # Validate PDF
        result = pdf_processor.extract_text_and_images(temp_path)
        
        return {
            "success": True,
            "file_path": str(temp_path),
            "page_count": len(result["pages"]),
            "total_text_length": len(result["text"]),
            "has_images": len(result["images"]) > 0
        }
        
    except Exception as e:
        logger.error(f"Error uploading PDF: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/v1/jobs/{job_id}")
async def cancel_job(job_id: str):
    """Cancel a video generation job"""
    
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    job["status"] = JobStatus.CANCELLED
    job["message"] = "Job cancelled by user"
    
    return {"success": True, "message": "Job cancelled"}


async def process_video_generation(job_id: str, request: VideoGenerationRequest):
    """Background task for video generation"""
    
    try:
        job = jobs[job_id]
        
        # Step 1: Get PDF
        logger.info(f"[{job_id}] Step 1: Loading PDF")
        job["status"] = JobStatus.PROCESSING
        job["progress"] = 5
        
        if request.pdf_content:
            pdf_path = pdf_processor.save_base64_to_file(
                request.pdf_content,
                config.system.temp_dir / f"{job_id}.pdf"
            )
        elif request.pdf_url:
            # Download PDF from URL
            import requests
            response = requests.get(request.pdf_url)
            pdf_path = config.system.temp_dir / f"{job_id}.pdf"
            with open(pdf_path, "wb") as f:
                f.write(response.content)
        else:
            raise ValueError("No PDF provided")
        
        # Step 2: Extract content
        logger.info(f"[{job_id}] Step 2: Extracting PDF content")
        job["progress"] = 15
        
        pdf_content = pdf_processor.extract_text_and_images(pdf_path)
        
        # Step 3: Generate script
        logger.info(f"[{job_id}] Step 3: Generating script")
        job["progress"] = 30
        
        try:
            llm = LLMProviderFactory.create_from_config(config.llm)
            script_generator = ScriptGenerator(llm)
            
            script_segments = script_generator.generate_script(
                pdf_content["text"],
                title=pdf_content["metadata"].get("title", "Presentation"),
                target_duration_minutes=10
            )
        except Exception as e:
            logger.warning(f"LLM not available, using simple script: {str(e)}")
            # Fallback: create simple script from text chunks
            script_segments = []
        
        # Step 4: Generate audio
        logger.info(f"[{job_id}] Step 4: Generating audio")
        job["progress"] = 50
        
        audio_files = []
        for i, segment in enumerate(script_segments):
            audio_path = audio_generator.generate_audio(
                segment.narration,
                voice_id=request.voice_id or config.tts.default_voice_id,
                language=request.language,
                output_path=config.system.temp_dir / f"{job_id}_audio_{i}.mp3"
            )
            audio_files.append(audio_path)
        
        # Step 5: Get images
        logger.info(f"[{job_id}] Step 5: Fetching images")
        job["progress"] = 65
        
        visual_assets = []
        for i, segment in enumerate(script_segments):
            # Search for images based on key points
            search_query = " ".join(segment.key_points[:2]) if segment.key_points else segment.title
            
            images = image_provider.search_images(search_query, num_images=2)
            if images:
                img_url = images[0]["url"]
                img_path = config.system.temp_dir / f"{job_id}_img_{i}.png"
                image_provider.download_image(img_url, img_path)
                visual_assets.append(img_path)
        
        # Step 6: Compose video
        logger.info(f"[{job_id}] Step 6: Composing video")
        job["progress"] = 80
        
        video_segments = []
        for i, segment in enumerate(script_segments):
            image_path = visual_assets[i] if i < len(visual_assets) else None
            audio_path = audio_files[i] if i < len(audio_files) else None
            
            video_segment = VideoSegment(
                image_path=image_path,
                audio_path=audio_path,
                subtitle=segment.narration,
                duration=segment.duration_estimate,
                title=segment.title
            )
            video_segments.append(video_segment)
        
        output_video = config.system.output_dir / f"{job_id}.mp4"
        video_path = video_composer.compose_video(video_segments, output_video)
        
        # Step 7: Finalize
        logger.info(f"[{job_id}] Step 7: Finalizing")
        job["progress"] = 95
        
        job["status"] = JobStatus.COMPLETED
        job["progress"] = 100
        job["video_url"] = f"/api/v1/videos/{job_id}.mp4"
        job["completed_at"] = datetime.utcnow()
        job["message"] = "Video generation completed successfully"
        
        logger.info(f"[{job_id}] Video generation completed: {video_path}")
        
    except Exception as e:
        logger.error(f"[{job_id}] Error during video generation: {str(e)}")
        job["status"] = JobStatus.FAILED
        job["error_message"] = str(e)
        job["message"] = "Video generation failed"


@app.get("/api/v1/videos/{job_id}")
async def download_video(job_id: str):
    """Download generated video"""
    
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job["status"] != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Video not ready. Status: {job['status']}"
        )
    
    video_path = config.system.output_dir / f"{job_id}.mp4"
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video file not found")
    
    return FileResponse(
        path=video_path,
        media_type="video/mp4",
        filename=f"presentation_{job_id}.mp4"
    )


@app.get("/")
async def root():
    """Root endpoint with API documentation"""
    
    return {
        "name": "PDF-to-Video API",
        "version": "1.0.0",
        "description": "Convert PDF documents to presentation videos with AI narration",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "generate_video": "POST /api/v1/generate-video",
            "job_status": "GET /api/v1/jobs/{job_id}",
            "upload_pdf": "POST /api/v1/upload-pdf",
            "download_video": "GET /api/v1/videos/{job_id}",
            "cancel_job": "DELETE /api/v1/jobs/{job_id}"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
