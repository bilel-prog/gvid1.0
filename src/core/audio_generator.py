"""
Audio and Text-to-Speech Module
Handles voice synthesis and audio generation
"""

from typing import Optional, List
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
import os
from pydantic import BaseModel


class TTSProvider(str, Enum):
    """Available TTS providers"""
    ELEVENLABS = "elevenlabs"
    F5_TTS = "f5_tts"
    GOOGLE = "google"
    AZURE = "azure"
    EDGE_TTS = "edge_tts"


@dataclass
class AudioSegment:
    """Audio segment with metadata"""
    text: str
    voice_id: str
    language: str
    file_path: Optional[Path] = None
    duration_seconds: float = 0.0
    sample_rate: int = 24000


class AudioGenerator:
    """Generate audio from text using TTS"""
    
    def __init__(self, provider: TTSProvider = TTSProvider.ELEVENLABS):
        """
        Initialize audio generator
        
        Args:
            provider: TTS provider to use
        """
        self.provider = provider
        self._validate_provider_setup()
    
    def _validate_provider_setup(self):
        """Validate that required API keys are configured"""
        if self.provider == TTSProvider.ELEVENLABS:
            if not os.getenv("ELEVENLABS_API_KEY"):
                raise ValueError("ELEVENLABS_API_KEY not set")
        elif self.provider == TTSProvider.F5_TTS:
            pass  # No API key needed, local model
        elif self.provider == TTSProvider.GOOGLE:
            if not os.getenv("GOOGLE_API_KEY"):
                raise ValueError("GOOGLE_API_KEY not set")
    
    def generate_audio(
        self,
        text: str,
        voice_id: str = "21m00Tcm4TlvDq8ikWAM",
        language: str = "en",
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Generate audio from text
        
        Args:
            text: Text to convert to speech
            voice_id: Voice ID to use (provider-specific)
            language: Language code (e.g., 'en', 'es', 'fr')
            output_path: Where to save the audio file
            
        Returns:
            Path to generated audio file
        """
        
        if self.provider == TTSProvider.ELEVENLABS:
            return self._generate_elevenlabs(text, voice_id, language, output_path)
        elif self.provider == TTSProvider.F5_TTS:
            return self._generate_f5_tts(text, voice_id, language, output_path)
        elif self.provider == TTSProvider.GOOGLE:
            return self._generate_google_tts(text, voice_id, language, output_path)
        elif self.provider == TTSProvider.EDGE_TTS:
            return self._generate_edge_tts(text, voice_id, language, output_path)
        else:
            raise ValueError(f"Provider {self.provider} not yet implemented")
    
    def _generate_elevenlabs(
        self,
        text: str,
        voice_id: str,
        language: str,
        output_path: Optional[Path]
    ) -> Path:
        """Generate audio using ElevenLabs API"""
        from elevenlabs.client import ElevenLabs
        
        try:
            client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
            
            # Generate audio using text_to_speech
            audio_generator = client.text_to_speech.convert(
                voice_id=voice_id,
                text=text,
                model_id="eleven_multilingual_v2"
            )
            
            # Determine output path
            if output_path is None:
                from tempfile import NamedTemporaryFile
                temp_file = NamedTemporaryFile(delete=False, suffix=".mp3")
                output_path = Path(temp_file.name)
                temp_file.close()
            else:
                output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save audio
            with open(output_path, "wb") as f:
                for chunk in audio_generator:
                    f.write(chunk)
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error generating audio with ElevenLabs: {str(e)}")
    
    def _generate_f5_tts(
        self,
        text: str,
        voice_id: str,
        language: str,
        output_path: Optional[Path]
    ) -> Path:
        """Generate audio using F5-TTS (local)"""
        try:
            # This is a placeholder - F5-TTS requires more complex setup
            # In practice, you'd use the F5-TTS library directly
            raise NotImplementedError("F5-TTS integration needs proper setup with model weights")
            
        except Exception as e:
            raise Exception(f"Error generating audio with F5-TTS: {str(e)}")
    
    def _generate_google_tts(
        self,
        text: str,
        voice_id: str,
        language: str,
        output_path: Optional[Path]
    ) -> Path:
        """Generate audio using Google Cloud Text-to-Speech"""
        try:
            from google.cloud import texttospeech
            import io
            
            # Create client
            client = texttospeech.TextToSpeechClient()
            
            # Set the text input
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Build the voice request
            voice = texttospeech.VoiceSelectionParams(
                language_code=language if language else "en-US",
                name=voice_id if voice_id != "21m00Tcm4TlvDq8ikWAM" else "en-US-Neural2-C",
                ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
            )
            
            # Select audio format
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3
            )
            
            # Perform the text-to-speech request
            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            # Determine output path
            if output_path is None:
                from tempfile import NamedTemporaryFile
                temp_file = NamedTemporaryFile(delete=False, suffix=".mp3")
                output_path = Path(temp_file.name)
                temp_file.close()
            else:
                output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save audio
            with open(output_path, "wb") as f:
                f.write(response.audio_content)
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error generating audio with Google TTS: {str(e)}")
    
    def _generate_edge_tts(
        self,
        text: str,
        voice_id: str,
        language: str,
        output_path: Optional[Path]
    ) -> Path:
        """Generate audio using Microsoft Edge TTS (FREE, no API key needed)"""
        import asyncio
        import edge_tts
        
        try:
            # Map to Edge TTS voice names
            # Default voices: en-US-AriaNeural (female), en-US-GuyNeural (male)
            voice_map = {
                "21m00Tcm4TlvDq8ikWAM": "en-US-AriaNeural",  # Default female
                "aria": "en-US-AriaNeural",
                "guy": "en-US-GuyNeural",
                "jenny": "en-US-JennyNeural",
                "male": "en-US-GuyNeural",
                "female": "en-US-AriaNeural"
            }
            
            voice = voice_map.get(voice_id.lower(), "en-US-AriaNeural")
            
            # Determine output path
            if output_path is None:
                from tempfile import NamedTemporaryFile
                temp_file = NamedTemporaryFile(delete=False, suffix=".mp3")
                output_path = Path(temp_file.name)
                temp_file.close()
            else:
                output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Generate audio using asyncio
            async def generate():
                communicate = edge_tts.Communicate(text, voice)
                await communicate.save(str(output_path))
            
            # Run async function
            asyncio.run(generate())
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error generating audio with Edge TTS: {str(e)}")
    
    def batch_generate(
        self,
        text_segments: List[str],
        voice_id: str = "21m00Tcm4TlvDq8ikWAM",
        language: str = "en",
        output_dir: Optional[Path] = None
    ) -> List[AudioSegment]:
        """
        Generate audio for multiple text segments
        
        Args:
            text_segments: List of text strings to convert
            voice_id: Voice ID to use
            language: Language code
            output_dir: Directory to save audio files
            
        Returns:
            List of AudioSegment objects
        """
        if output_dir is None:
            from tempfile import mkdtemp
            output_dir = Path(mkdtemp())
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        audio_segments = []
        for i, text in enumerate(text_segments):
            output_path = output_dir / f"segment_{i:04d}.mp3"
            
            try:
                file_path = self.generate_audio(text, voice_id, language, output_path)
                duration = self._get_audio_duration(file_path)
                
                segment = AudioSegment(
                    text=text,
                    voice_id=voice_id,
                    language=language,
                    file_path=file_path,
                    duration_seconds=duration
                )
                audio_segments.append(segment)
                
            except Exception as e:
                print(f"Warning: Failed to generate audio for segment {i}: {str(e)}")
                continue
        
        return audio_segments
    
    def _get_audio_duration(self, audio_path: Path) -> float:
        """Get duration of an audio file in seconds"""
        try:
            from moviepy.editor import AudioFileClip
            audio = AudioFileClip(str(audio_path))
            duration = audio.duration
            audio.close()
            return duration
        except Exception as e:
            print(f"Warning: Could not determine audio duration: {str(e)}")
            # Rough estimate: 130 words per minute
            return 0.0


class AudioMixer:
    """Mix and combine audio files"""
    
    @staticmethod
    def combine_audio_files(
        audio_files: List[Path],
        output_path: Path,
        transitions: str = "cut"
    ) -> Path:
        """
        Combine multiple audio files
        
        Args:
            audio_files: List of audio file paths
            output_path: Output file path
            transitions: Type of transition between audio files
            
        Returns:
            Path to combined audio file
        """
        from moviepy.editor import AudioFileClip, concatenate_audioclips
        
        try:
            audio_clips = [AudioFileClip(str(f)) for f in audio_files]
            combined = concatenate_audioclips(audio_clips)
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            combined.write_audiofile(str(output_path), verbose=False, logger=None)
            
            # Clean up
            combined.close()
            for clip in audio_clips:
                clip.close()
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error combining audio files: {str(e)}")
    
    @staticmethod
    def add_background_music(
        narration_audio: Path,
        background_music: Path,
        output_path: Path,
        music_volume: float = 0.2
    ) -> Path:
        """
        Overlay background music on narration
        
        Args:
            narration_audio: Main narration audio
            background_music: Background music file
            output_path: Output file path
            music_volume: Volume of background music (0.0 to 1.0)
            
        Returns:
            Path to mixed audio file
        """
        from moviepy.editor import AudioFileClip, CompositeAudioClip
        
        try:
            narration = AudioFileClip(str(narration_audio))
            music = AudioFileClip(str(background_music))
            
            # Adjust music volume
            music = music.volumex(music_volume)
            
            # Loop music if it's shorter than narration
            if music.duration < narration.duration:
                # Repeat music to match duration
                num_repeats = int(narration.duration / music.duration) + 1
                music_clips = [music.copy() for _ in range(num_repeats)]
                music = concatenate_audioclips(music_clips).subclipped(0, narration.duration)
            else:
                # Trim music to match narration duration
                music = music.subclipped(0, narration.duration)
            
            # Composite audio
            composite = CompositeAudioClip([narration, music])
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            composite.write_audiofile(str(output_path), verbose=False, logger=None)
            
            # Clean up
            narration.close()
            music.close()
            composite.close()
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error adding background music: {str(e)}")


class SubtitleGenerator:
    """Generate subtitle files from text and timing information"""
    
    @staticmethod
    def generate_srt(
        segments: List[dict],
        output_path: Path
    ) -> Path:
        """
        Generate SRT subtitle file
        
        Args:
            segments: List of dicts with 'text', 'start', 'end' (in seconds)
            output_path: Output SRT file path
            
        Returns:
            Path to SRT file
        """
        
        def seconds_to_srt_time(seconds: float) -> str:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, 1):
                f.write(f"{i}\n")
                f.write(f"{seconds_to_srt_time(segment['start'])} --> {seconds_to_srt_time(segment['end'])}\n")
                f.write(f"{segment['text']}\n\n")
        
        return output_path
    
    @staticmethod
    def generate_vtt(
        segments: List[dict],
        output_path: Path
    ) -> Path:
        """Generate WebVTT subtitle file"""
        
        def seconds_to_vtt_time(seconds: float) -> str:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("WEBVTT\n\n")
            for segment in segments:
                f.write(f"{seconds_to_vtt_time(segment['start'])} --> {seconds_to_vtt_time(segment['end'])}\n")
                f.write(f"{segment['text']}\n\n")
        
        return output_path
