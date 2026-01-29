"""
Video Composition Module
Combines visual, audio, and subtitle elements into final video
"""

from typing import Optional, List
from pathlib import Path
from dataclasses import dataclass
from moviepy.editor import (
    ImageClip, AudioFileClip, VideoFileClip,
    concatenate_videoclips, CompositeVideoClip,
    CompositeAudioClip, TextClip
)
import subprocess


@dataclass
class VideoSegment:
    """A segment of the video"""
    image_path: Optional[Path]
    audio_path: Optional[Path]
    subtitle: Optional[str]
    duration: float
    title: Optional[str] = None


class VideoComposer:
    """Compose video from multiple elements"""
    
    def __init__(
        self,
        resolution: tuple = (1920, 1080),
        fps: int = 30,
        codec: str = "libx264",
        bitrate: str = "5000k"
    ):
        """
        Initialize video composer
        
        Args:
            resolution: Video resolution (width, height)
            fps: Frames per second
            codec: Video codec to use
            bitrate: Bitrate for encoding
        """
        self.resolution = resolution
        self.fps = fps
        self.codec = codec
        self.bitrate = bitrate
    
    def compose_video(
        self,
        segments: List[VideoSegment],
        output_path: Path,
        background_color: tuple = (0, 0, 0)
    ) -> Path:
        """
        Compose segments into a complete video
        
        Args:
            segments: List of VideoSegment objects
            output_path: Path to save final video
            background_color: Background RGB color
            
        Returns:
            Path to created video file
        """
        
        try:
            video_clips = []
            
            for segment in segments:
                clip = self._create_video_clip(segment, background_color)
                if clip:
                    video_clips.append(clip)
            
            if not video_clips:
                raise ValueError("No valid video clips could be created")
            
            # Concatenate clips
            final_video = concatenate_videoclips(video_clips)
            
            # Write video file
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            final_video.write_videofile(
                str(output_path),
                fps=self.fps,
                codec=self.codec,
                audio_codec='aac',
                verbose=False,
                logger=None,
                bitrate=self.bitrate
            )
            
            # Clean up
            final_video.close()
            for clip in video_clips:
                clip.close()
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error composing video: {str(e)}")
    
    def _create_video_clip(
        self,
        segment: VideoSegment,
        background_color: tuple
    ) -> Optional[VideoFileClip]:
        """Create a video clip from a segment"""
        
        try:
            # Create base image clip
            if segment.image_path:
                image_clip = ImageClip(str(segment.image_path))
                image_clip = image_clip.set_duration(segment.duration)
                video_clip = image_clip.resize(height=self.resolution[1])
            else:
                # Create blank clip if no image
                video_clip = ImageClip(
                    color=background_color,
                    size=self.resolution
                ).set_duration(segment.duration)
            
            # Add audio
            if segment.audio_path:
                audio = AudioFileClip(str(segment.audio_path))
                video_clip = video_clip.set_audio(audio)
            
            # Add subtitle/text overlay
            if segment.subtitle:
                txt_clip = TextClip(
                    segment.subtitle,
                    fontsize=48,
                    color='white',
                    bg_color='black',
                    method='caption',
                    size=self.resolution
                )
                txt_clip = txt_clip.set_duration(segment.duration)
                txt_clip = txt_clip.set_position(('center', 'bottom'))
                video_clip = CompositeVideoClip([video_clip, txt_clip])
            
            return video_clip
            
        except Exception as e:
            print(f"Error creating video clip: {str(e)}")
            return None
    
    def add_background_music(
        self,
        video_path: Path,
        music_path: Path,
        output_path: Path,
        music_volume: float = 0.3
    ) -> Path:
        """
        Add background music to video
        
        Args:
            video_path: Path to input video
            music_path: Path to background music
            output_path: Path to output video
            music_volume: Volume of background music (0-1)
            
        Returns:
            Path to video with music
        """
        
        try:
            video = VideoFileClip(str(video_path))
            music = AudioFileClip(str(music_path))
            
            # Adjust music volume
            music = music.volumex(music_volume)
            
            # Get original audio from video
            original_audio = video.audio
            
            # Mix audio tracks
            if original_audio:
                # Get original audio volume
                original_audio = original_audio.volumex(0.8)
                
                # Create composite audio
                composite_audio = CompositeAudioClip([original_audio, music])
            else:
                composite_audio = music
            
            # Set audio
            final_video = video.set_audio(composite_audio)
            
            # Write output
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            final_video.write_videofile(
                str(output_path),
                fps=self.fps,
                codec=self.codec,
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            # Clean up
            video.close()
            music.close()
            final_video.close()
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error adding background music: {str(e)}")
    
    def add_subtitle_track(
        self,
        video_path: Path,
        subtitle_path: Path,
        output_path: Path
    ) -> Path:
        """
        Add SRT subtitle file to video
        
        Args:
            video_path: Path to input video
            subtitle_path: Path to SRT subtitle file
            output_path: Path to output video
            
        Returns:
            Path to video with subtitles
        """
        
        try:
            # Use ffmpeg to add subtitle track
            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-i', str(subtitle_path),
                '-c:v', 'copy',
                '-c:a', 'copy',
                '-c:s', 'mov_text',
                '-metadata:s:s:0', 'language=eng',
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            return output_path
            
        except Exception as e:
            print(f"Warning: Could not add subtitle track with ffmpeg: {str(e)}")
            # Continue without subtitles
            return video_path
    
    def optimize_for_web(
        self,
        video_path: Path,
        output_path: Path,
        max_bitrate: str = "2500k"
    ) -> Path:
        """
        Optimize video for web delivery
        
        Args:
            video_path: Path to input video
            output_path: Path to output video
            max_bitrate: Maximum bitrate for optimization
            
        Returns:
            Path to optimized video
        """
        
        try:
            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-vf', 'scale=1280:-1',  # Scale down to 720p equivalent
                '-b:v', max_bitrate,
                '-maxrate', max_bitrate,
                '-bufsize', '2500k',
                '-c:a', 'aac',
                '-b:a', '128k',
                '-movflags', '+faststart',
                str(output_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            return output_path
            
        except Exception as e:
            print(f"Warning: Could not optimize video: {str(e)}")
            # Return original if optimization fails
            return video_path
    
    def create_thumbnail(
        self,
        video_path: Path,
        output_path: Path,
        timestamp: float = 0.0,
        size: tuple = (320, 180)
    ) -> Path:
        """
        Extract a frame from video as thumbnail
        
        Args:
            video_path: Path to video
            output_path: Path to save thumbnail
            timestamp: Frame time in seconds
            size: Thumbnail size (width, height)
            
        Returns:
            Path to thumbnail image
        """
        
        try:
            video = VideoFileClip(str(video_path))
            frame = video.get_frame(timestamp)
            
            from PIL import Image
            img = Image.fromarray(frame)
            img.thumbnail(size)
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path)
            
            video.close()
            
            return output_path
            
        except Exception as e:
            print(f"Error creating thumbnail: {str(e)}")
            return output_path


class VideoQualityAnalyzer:
    """Analyze video quality and properties"""
    
    @staticmethod
    def get_video_info(video_path: Path) -> dict:
        """Get video file information"""
        
        try:
            video = VideoFileClip(str(video_path))
            
            info = {
                "duration_seconds": video.duration,
                "fps": video.fps,
                "resolution": video.size,
                "width": video.w,
                "height": video.h,
                "has_audio": video.audio is not None,
                "audio_fps": video.audio.fps if video.audio else None
            }
            
            video.close()
            
            return info
            
        except Exception as e:
            print(f"Error getting video info: {str(e)}")
            return {}
    
    @staticmethod
    def get_file_size_mb(file_path: Path) -> float:
        """Get file size in MB"""
        return file_path.stat().st_size / (1024 * 1024)
