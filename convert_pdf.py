#!/usr/bin/env python
"""
Simple PDF to Video Converter - One Command
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from core.pdf_processor import PDFProcessor
from core.audio_generator import AudioGenerator, TTSProvider
from utils.config import get_config
from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip
import subprocess

def convert_pdf_to_video(pdf_path: str, duration_minutes: int = 10):
    """Convert PDF to video"""
    
    print(f"[START] Converting: {pdf_path}")
    config = get_config()
    
    # Step 1: Extract PDF
    print("[1/3] Extracting PDF...")
    pdf_processor = PDFProcessor()
    result = pdf_processor.extract_text_and_images(pdf_path)
    text = result.get("text", "")[:2000]  # Limit text
    print(f"      Extracted {len(text)} chars")
    
    # Create simple narration from extracted text
    narration = text[:500] if text else "This is a presentation video generated from a PDF document."
    print(f"[2/3] Creating narration...")
    print(f"      Using PDF text for narration")
    
    # Step 2: Generate audio
    print("[3/3] Generating video...")
    audio_gen = AudioGenerator(provider=TTSProvider.EDGE_TTS)
    audio_path = audio_gen.generate_audio(
        narration,
        output_path=Path(config.system.temp_dir) / "narration.mp3"
    )
    print(f"      Audio created")
    
    # Step 3: Create video from PDF pages
    pages = pdf_processor.render_all_pages(
        Path(pdf_path), 
        Path(config.system.temp_dir) / "pdf_pages"
    )
    
    # Calculate duration per page to reach target duration
    total_pages = len(pages)
    duration_per_page = (duration_minutes * 60) / max(total_pages, 1)
    
    print(f"      Rendering {total_pages} pages ({duration_per_page:.1f}s each)...")
    
    # Create video clips with proper FPS
    clips = []
    for page_img in pages:
        clip = ImageClip(str(page_img)).set_duration(duration_per_page)
        clip.fps = 24  # Set FPS on clip
        clips.append(clip)
    
    # Concatenate
    video = concatenate_videoclips(clips)
    video.fps = 24  # Ensure FPS is set
    
    # Add audio
    audio = AudioFileClip(str(audio_path))
    video = video.set_audio(audio)
    
    # Save with minimal encoding
    output = Path(config.system.output_dir) / "video.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"      Writing video to {output}...")
    # Use simple, compatible settings
    video.write_videofile(
        str(output), 
        fps=24,
        codec='mpeg4',  # Use MPEG4 codec (more universal)
        audio_codec='libmp3lame',
        verbose=False, 
        logger=None
    )
    
    size_mb = output.stat().st_size / 1024 / 1024
    print(f"\n[DONE] Video created: {output}")
    print(f"       Size: {size_mb:.1f} MB")
    print(f"       Duration: ~{duration_minutes} minutes")
    
    return output

if __name__ == "__main__":
    pdf_file = r"C:\Users\KHB19\Downloads\delete.pdf"
    
    if not Path(pdf_file).exists():
        print(f"[ERROR] PDF not found: {pdf_file}")
        sys.exit(1)
    
    try:
        convert_pdf_to_video(pdf_file, duration_minutes=10)
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
