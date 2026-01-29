"""
PDF Processing Module
Handles PDF extraction, text extraction, and content analysis
"""

import io
import base64
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import fitz  # PyMuPDF
from PIL import Image
from pypdf import PdfReader


class PDFProcessor:
    """Process PDF files for video generation"""
    
    def __init__(self):
        self.supported_extensions = ['.pdf']
    
    def extract_text_and_images(
        self,
        pdf_path: Path
    ) -> Dict[str, any]:
        """
        Extract text and images from PDF
        
        Returns:
            dict with 'text', 'pages', 'images', 'metadata'
        """
        try:
            # Open PDF with PyMuPDF
            doc = fitz.open(str(pdf_path))
            
            result = {
                "text": "",
                "pages": [],
                "images": [],
                "metadata": self._extract_metadata(doc)
            }
            
            # Process each page
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Extract text
                page_text = page.get_text()
                result["text"] += page_text + "\n\n"
                
                # Store page info
                page_info = {
                    "page_number": page_num + 1,
                    "text": page_text,
                    "word_count": len(page_text.split()),
                    "has_images": len(page.get_images()) > 0
                }
                result["pages"].append(page_info)
                
                # Extract images
                page_images = self._extract_page_images(page, page_num)
                result["images"].extend(page_images)
            
            doc.close()
            return result
            
        except Exception as e:
            raise Exception(f"Error extracting PDF content: {str(e)}")
    
    def _extract_metadata(self, doc: fitz.Document) -> Dict:
        """Extract PDF metadata"""
        metadata = doc.metadata or {}
        return {
            "title": metadata.get("title", "Untitled"),
            "author": metadata.get("author", "Unknown"),
            "subject": metadata.get("subject", ""),
            "creator": metadata.get("creator", ""),
            "producer": metadata.get("producer", ""),
            "creation_date": metadata.get("creationDate", ""),
            "modification_date": metadata.get("modDate", ""),
            "page_count": len(doc),
            "format": metadata.get("format", "PDF")
        }
    
    def _extract_page_images(
        self,
        page: fitz.Page,
        page_num: int
    ) -> List[Dict]:
        """Extract all images from a PDF page"""
        images = []
        image_list = page.get_images(full=True)
        
        for img_index, img in enumerate(image_list):
            try:
                xref = img[0]
                base_image = page.parent.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                
                # Convert to PIL Image
                pil_image = Image.open(io.BytesIO(image_bytes))
                
                images.append({
                    "page_number": page_num + 1,
                    "image_index": img_index + 1,
                    "format": image_ext,
                    "size": pil_image.size,
                    "mode": pil_image.mode,
                    "data": base64.b64encode(image_bytes).decode('utf-8')
                })
            except Exception as e:
                print(f"Warning: Could not extract image {img_index} from page {page_num}: {e}")
                continue
        
        return images
    
    def render_page_as_image(
        self,
        pdf_path: Path,
        page_num: int,
        dpi: int = 150
    ) -> Image.Image:
        """Render a specific PDF page as an image"""
        try:
            doc = fitz.open(str(pdf_path))
            page = doc[page_num]
            
            # Render page to pixmap
            mat = fitz.Matrix(dpi / 72, dpi / 72)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            
            doc.close()
            return img
            
        except Exception as e:
            raise Exception(f"Error rendering page {page_num}: {str(e)}")
    
    def render_all_pages(
        self,
        pdf_path: Path,
        output_dir: Path,
        dpi: int = 150
    ) -> List[Path]:
        """Render all PDF pages as images"""
        output_dir.mkdir(parents=True, exist_ok=True)
        image_paths = []
        
        try:
            doc = fitz.open(str(pdf_path))
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Render page
                mat = fitz.Matrix(dpi / 72, dpi / 72)
                pix = page.get_pixmap(matrix=mat)
                
                # Save as PNG
                output_path = output_dir / f"page_{page_num + 1:04d}.png"
                pix.save(str(output_path))
                image_paths.append(output_path)
            
            doc.close()
            return image_paths
            
        except Exception as e:
            raise Exception(f"Error rendering pages: {str(e)}")
    
    def chunk_text_by_sections(
        self,
        text: str,
        chunk_size: int = 1000,
        overlap: int = 200
    ) -> List[Dict[str, any]]:
        """
        Split text into logical chunks for processing
        
        Args:
            text: Full text to chunk
            chunk_size: Target size for each chunk
            overlap: Overlap between chunks
            
        Returns:
            List of chunks with metadata
        """
        # Simple chunking by paragraphs
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        chunk_index = 0
        
        for para in paragraphs:
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append({
                        "index": chunk_index,
                        "text": current_chunk.strip(),
                        "word_count": len(current_chunk.split()),
                        "char_count": len(current_chunk)
                    })
                    chunk_index += 1
                
                # Start new chunk with overlap
                current_chunk = para + "\n\n"
        
        # Add final chunk
        if current_chunk:
            chunks.append({
                "index": chunk_index,
                "text": current_chunk.strip(),
                "word_count": len(current_chunk.split()),
                "char_count": len(current_chunk)
            })
        
        return chunks
    
    def analyze_content_structure(self, text: str) -> Dict:
        """Analyze the structure and content of the PDF text"""
        lines = text.split('\n')
        
        analysis = {
            "total_characters": len(text),
            "total_words": len(text.split()),
            "total_lines": len(lines),
            "average_words_per_line": len(text.split()) / max(len(lines), 1),
            "has_sections": False,
            "sections": [],
            "estimated_reading_time_minutes": len(text.split()) / 200  # ~200 wpm
        }
        
        # Detect potential section headers (lines that are short and potentially titles)
        for i, line in enumerate(lines):
            line = line.strip()
            if line and len(line) < 100 and len(line.split()) < 10:
                # Check if next line is empty (common for headers)
                if i + 1 < len(lines) and not lines[i + 1].strip():
                    analysis["sections"].append({
                        "line_number": i + 1,
                        "title": line,
                        "estimated_importance": self._estimate_importance(line)
                    })
        
        analysis["has_sections"] = len(analysis["sections"]) > 0
        
        return analysis
    
    def _estimate_importance(self, text: str) -> float:
        """Estimate importance of a section header based on keywords"""
        important_keywords = [
            'introduction', 'abstract', 'conclusion', 'results', 
            'methods', 'discussion', 'summary', 'overview',
            'chapter', 'section', 'key', 'important'
        ]
        
        text_lower = text.lower()
        importance = 0.5  # baseline
        
        for keyword in important_keywords:
            if keyword in text_lower:
                importance += 0.1
        
        return min(importance, 1.0)
    
    def save_base64_to_file(self, base64_data: str, output_path: Path) -> Path:
        """Save base64 encoded data to file"""
        try:
            # Remove data URL prefix if present
            if ',' in base64_data:
                base64_data = base64_data.split(',')[1]
            
            # Decode and save
            pdf_bytes = base64.b64decode(base64_data)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'wb') as f:
                f.write(pdf_bytes)
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error saving base64 to file: {str(e)}")
