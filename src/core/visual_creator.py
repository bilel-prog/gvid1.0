"""
Visual Content Creator Module
Handles image generation, fetching, and rendering
"""

from typing import Optional, List, Dict
from pathlib import Path
from dataclasses import dataclass
import requests
import base64
from PIL import Image, ImageDraw, ImageFont
import io


@dataclass
class VisualAsset:
    """Visual asset for video"""
    type: str  # 'image', 'slide', 'text_overlay'
    file_path: Optional[Path]
    duration_seconds: float
    description: str


class ImageSearchProvider:
    """Fetch images from external sources"""
    
    def __init__(self, unsplash_api_key: Optional[str] = None):
        """
        Initialize image provider
        
        Args:
            unsplash_api_key: Unsplash API key
        """
        self.unsplash_api_key = unsplash_api_key or ""
    
    def search_images(
        self,
        query: str,
        num_images: int = 5,
        orientation: str = "landscape"
    ) -> List[Dict]:
        """
        Search for images matching query
        
        Args:
            query: Search query
            num_images: Number of images to fetch
            orientation: Image orientation (landscape, portrait, squarish)
            
        Returns:
            List of image info dicts with 'url', 'title', 'author'
        """
        
        if not self.unsplash_api_key:
            return []
        
        try:
            headers = {"Authorization": f"Client-ID {self.unsplash_api_key}"}
            
            response = requests.get(
                "https://api.unsplash.com/search/photos",
                params={
                    "query": query,
                    "per_page": num_images,
                    "orientation": orientation,
                    "content_filter": "high"
                },
                headers=headers,
                timeout=10
            )
            
            if response.status_code != 200:
                return []
            
            images = []
            for photo in response.json().get("results", []):
                images.append({
                    "url": photo["urls"]["regular"],
                    "title": photo.get("alt_description", "Image"),
                    "author": photo["user"]["name"],
                    "attribution_url": photo["links"]["html"]
                })
            
            return images
            
        except Exception as e:
            print(f"Error searching images: {str(e)}")
            return []
    
    def download_image(
        self,
        image_url: str,
        output_path: Path,
        size: tuple = (1920, 1080)
    ) -> Optional[Path]:
        """
        Download and resize image
        
        Args:
            image_url: URL of image to download
            output_path: Where to save the image
            size: Target image size (width, height)
            
        Returns:
            Path to saved image or None on error
        """
        try:
            response = requests.get(image_url, timeout=10)
            if response.status_code != 200:
                return None
            
            # Open and resize image
            img = Image.open(io.BytesIO(response.content))
            img = img.convert('RGB')
            
            # Resize with aspect ratio preservation
            img.thumbnail(size, Image.Resampling.LANCZOS)
            
            # Pad to exact size
            padded = Image.new('RGB', size, color=(0, 0, 0))
            offset = ((size[0] - img.width) // 2, (size[1] - img.height) // 2)
            padded.paste(img, offset)
            
            # Save
            output_path.parent.mkdir(parents=True, exist_ok=True)
            padded.save(output_path, 'PNG')
            
            return output_path
            
        except Exception as e:
            print(f"Error downloading image: {str(e)}")
            return None


class VisualComposer:
    """Compose visuals with text overlays and effects"""
    
    @staticmethod
    def add_text_overlay(
        image_path: Path,
        text: str,
        output_path: Path,
        position: str = "bottom",
        font_size: int = 48,
        text_color: tuple = (255, 255, 255),
        background_color: tuple = (0, 0, 0),
        opacity: float = 0.7
    ) -> Path:
        """
        Add text overlay to image
        
        Args:
            image_path: Path to source image
            text: Text to overlay
            output_path: Path to save modified image
            position: Text position (top, bottom, center)
            font_size: Font size
            text_color: RGB color tuple for text
            background_color: RGB color for background
            opacity: Background opacity (0-1)
            
        Returns:
            Path to modified image
        """
        
        try:
            # Open image
            img = Image.open(image_path).convert('RGB')
            draw = ImageDraw.Draw(img, 'RGBA')
            
            # Try to load a nice font, fall back to default
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
            
            # Wrap text
            lines = VisualComposer._wrap_text(text, font_size)
            
            # Calculate text bounding box
            bbox = draw.multiline_textbbox((0, 0), "\n".join(lines), font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Determine position
            img_width, img_height = img.size
            
            if position == "bottom":
                x = (img_width - text_width) // 2
                y = img_height - text_height - 20
            elif position == "top":
                x = (img_width - text_width) // 2
                y = 20
            else:  # center
                x = (img_width - text_width) // 2
                y = (img_height - text_height) // 2
            
            # Draw background
            bg_color = (*background_color, int(255 * opacity))
            bg_bbox = [x - 10, y - 10, x + text_width + 10, y + text_height + 10]
            draw.rectangle(bg_bbox, fill=bg_color)
            
            # Draw text
            draw.multiline_text((x, y), "\n".join(lines), font=font, fill=text_color)
            
            # Save
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path)
            
            return output_path
            
        except Exception as e:
            print(f"Error adding text overlay: {str(e)}")
            return image_path
    
    @staticmethod
    def _wrap_text(text: str, font_size: int, max_width: int = 80) -> List[str]:
        """Wrap text to multiple lines"""
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            if len(current_line) + len(word) + 1 <= max_width:
                if current_line:
                    current_line += " " + word
                else:
                    current_line = word
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    @staticmethod
    def create_title_slide(
        title: str,
        subtitle: str,
        output_path: Path,
        size: tuple = (1920, 1080),
        background_color: tuple = (30, 30, 60)
    ) -> Path:
        """
        Create a title slide image
        
        Args:
            title: Main title text
            subtitle: Subtitle text
            output_path: Path to save image
            size: Image dimensions
            background_color: Background RGB color
            
        Returns:
            Path to created image
        """
        
        try:
            # Create image with gradient background
            img = Image.new('RGB', size, color=background_color)
            draw = ImageDraw.Draw(img)
            
            # Try to load fonts
            try:
                title_font = ImageFont.truetype("arial.ttf", 80)
                subtitle_font = ImageFont.truetype("arial.ttf", 48)
            except:
                title_font = ImageFont.load_default()
                subtitle_font = ImageFont.load_default()
            
            # Draw title
            title_bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (size[0] - title_width) // 2
            title_y = size[1] // 2 - 100
            
            draw.text((title_x, title_y), title, font=title_font, fill=(255, 255, 255))
            
            # Draw subtitle
            subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
            subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
            subtitle_x = (size[0] - subtitle_width) // 2
            subtitle_y = title_y + 120
            
            draw.text((subtitle_x, subtitle_y), subtitle, font=subtitle_font, fill=(200, 200, 200))
            
            # Save
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path)
            
            return output_path
            
        except Exception as e:
            print(f"Error creating title slide: {str(e)}")
            return output_path


class VisualAssetManager:
    """Manage visual assets for video generation"""
    
    def __init__(self, asset_dir: Path):
        """
        Initialize visual asset manager
        
        Args:
            asset_dir: Directory to store visual assets
        """
        self.asset_dir = Path(asset_dir)
        self.asset_dir.mkdir(parents=True, exist_ok=True)
        self.assets: List[VisualAsset] = []
    
    def add_image(
        self,
        image_path: Path,
        duration: float,
        description: str = ""
    ) -> VisualAsset:
        """Add an image asset"""
        
        asset = VisualAsset(
            type='image',
            file_path=image_path,
            duration_seconds=duration,
            description=description
        )
        self.assets.append(asset)
        return asset
    
    def create_image_sequence(
        self,
        images: List[Path],
        duration_per_image: float
    ) -> List[VisualAsset]:
        """Create a sequence of images for video"""
        
        assets = []
        for img_path in images:
            asset = self.add_image(img_path, duration_per_image)
            assets.append(asset)
        
        return assets
    
    def get_total_duration(self) -> float:
        """Get total duration of all visual assets"""
        return sum(asset.duration_seconds for asset in self.assets)
    
    def get_assets_by_duration(self, target_duration: float) -> List[VisualAsset]:
        """Get assets that fit within target duration"""
        
        current_duration = 0.0
        selected_assets = []
        
        for asset in self.assets:
            if current_duration + asset.duration_seconds <= target_duration:
                selected_assets.append(asset)
                current_duration += asset.duration_seconds
        
        return selected_assets
