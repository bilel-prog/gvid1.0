"""
Script and Content Generation Module
Uses LLMs to generate presentation scripts from PDF content
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class ScriptStyle(str, Enum):
    """Style options for generated scripts"""
    ACADEMIC = "academic"  # Formal, detailed
    EDUCATIONAL = "educational"  # Clear, engaging
    CASUAL = "casual"  # Conversational
    PROFESSIONAL = "professional"  # Business-focused


@dataclass
class ScriptSegment:
    """A segment of the generated script"""
    index: int
    title: str
    narration: str
    duration_estimate: float  # Estimated speaking duration in seconds
    key_points: List[str]
    visual_suggestions: List[str]  # Suggested visuals for this segment


class ScriptGenerator:
    """Generate presentation scripts from PDF content"""
    
    def __init__(self, llm_provider=None):
        """
        Initialize script generator
        
        Args:
            llm_provider: LLM provider instance for text generation
        """
        self.llm = llm_provider
    
    def generate_script(
        self,
        pdf_text: str,
        title: str = "Presentation",
        style: ScriptStyle = ScriptStyle.EDUCATIONAL,
        target_duration_minutes: int = 10,
        key_points_per_segment: int = 3
    ) -> List[ScriptSegment]:
        """
        Generate a complete presentation script from PDF content
        
        Args:
            pdf_text: Full extracted text from PDF
            title: Title of the presentation
            style: Style of the presentation script
            target_duration_minutes: Target duration for the video
            key_points_per_segment: Number of key points per segment
            
        Returns:
            List of ScriptSegment objects
        """
        if not self.llm:
            raise ValueError("LLM provider not configured")
        
        # Create the prompt for script generation
        prompt = self._create_script_prompt(
            pdf_text,
            title,
            style,
            target_duration_minutes,
            key_points_per_segment
        )
        
        # Generate script using LLM
        response = self.llm.generate(prompt)
        
        # Parse the response into script segments
        segments = self._parse_script_response(response)
        
        return segments
    
    def _create_script_prompt(
        self,
        pdf_text: str,
        title: str,
        style: ScriptStyle,
        target_duration_minutes: int,
        key_points_per_segment: int
    ) -> str:
        """Create a detailed prompt for the LLM"""
        
        style_descriptions = {
            ScriptStyle.ACADEMIC: "formal and detailed, suitable for academic presentations",
            ScriptStyle.EDUCATIONAL: "clear and engaging, suitable for educational videos",
            ScriptStyle.CASUAL: "conversational and friendly, as if talking to colleagues",
            ScriptStyle.PROFESSIONAL: "professional and business-focused"
        }
        
        prompt = f"""You are an expert presentation script writer. Generate a presentation script from the following PDF content.

Title: {title}
Target Duration: {target_duration_minutes} minutes
Style: {style_descriptions[style]}
Key Points per Segment: {key_points_per_segment}

PDF Content:
{pdf_text[:5000]}  # Truncate to first 5000 chars to avoid token limits

Please generate the script in the following JSON format:
{{
  "segments": [
    {{
      "index": 0,
      "title": "Section Title",
      "narration": "The narration text for this segment. Keep it concise and engaging.",
      "key_points": ["Point 1", "Point 2", "Point 3"],
      "visual_suggestions": ["Show diagram", "Display chart", "Show relevant image"]
    }},
    ...
  ],
  "total_estimated_duration_seconds": 600
}}

Guidelines:
1. Create 5-8 segments that flow naturally
2. Make each segment narration 60-120 words (30-60 seconds at normal speaking pace)
3. Extract only the most important key points
4. Suggest specific visuals that would enhance understanding
5. Ensure the total duration roughly matches the target
6. Use {style} tone throughout
7. Make it engaging and suitable for a video audience

Generate only valid JSON, no additional text."""
        
        return prompt
    
    def _parse_script_response(self, response: str) -> List[ScriptSegment]:
        """Parse LLM response into ScriptSegment objects"""
        import json
        
        try:
            # Extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                raise ValueError("No JSON found in response")
            
            json_str = response[json_start:json_end]
            data = json.loads(json_str)
            
            segments = []
            for seg_data in data.get("segments", []):
                # Estimate narration duration (roughly 130 words per minute = 2.17 words/second)
                word_count = len(seg_data["narration"].split())
                duration_estimate = word_count / 2.17
                
                segment = ScriptSegment(
                    index=seg_data["index"],
                    title=seg_data["title"],
                    narration=seg_data["narration"],
                    duration_estimate=duration_estimate,
                    key_points=seg_data["key_points"],
                    visual_suggestions=seg_data["visual_suggestions"]
                )
                segments.append(segment)
            
            return segments
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}")
    
    def generate_subtitles(
        self,
        narration: str,
        max_chars_per_line: int = 60
    ) -> List[Dict[str, str]]:
        """
        Generate subtitle lines from narration text
        
        Args:
            narration: Full narration text
            max_chars_per_line: Maximum characters per subtitle line
            
        Returns:
            List of subtitle segments with timing info
        """
        sentences = self._split_into_sentences(narration)
        subtitles = []
        
        for i, sentence in enumerate(sentences):
            # Split long sentences into multiple lines
            lines = self._wrap_text(sentence, max_chars_per_line)
            
            subtitles.append({
                "index": i + 1,
                "text": " ".join(lines),
                "start_time_seconds": self._estimate_timing(subtitles),
                "duration_seconds": self._estimate_duration(sentence)
            })
        
        return subtitles
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        import re
        # Simple sentence splitter
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _wrap_text(self, text: str, max_width: int) -> List[str]:
        """Wrap text to specified width"""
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
    
    def _estimate_timing(self, existing_subtitles: List[Dict]) -> float:
        """Estimate start time based on existing subtitles"""
        if not existing_subtitles:
            return 0.0
        
        last = existing_subtitles[-1]
        return last["start_time_seconds"] + last["duration_seconds"]
    
    def _estimate_duration(self, text: str) -> float:
        """Estimate speaking duration based on word count"""
        word_count = len(text.split())
        # Average speaking pace: ~130 words per minute = 2.17 words/second
        return word_count / 2.17


class KeyPointExtractor:
    """Extract key points from PDF content"""
    
    def __init__(self, llm_provider=None):
        self.llm = llm_provider
    
    def extract_key_points(
        self,
        text: str,
        num_points: int = 5,
        context_length: int = 500
    ) -> List[str]:
        """
        Extract key points from text using LLM
        
        Args:
            text: Text to extract from
            num_points: Number of key points to extract
            context_length: Max characters to analyze
            
        Returns:
            List of key point strings
        """
        if not self.llm:
            return self._extract_key_points_simple(text, num_points)
        
        prompt = f"""Extract the {num_points} most important key points from the following text.

Return ONLY a JSON array of strings, like: ["Point 1", "Point 2", "Point 3"]

Text:
{text[:context_length]}"""
        
        response = self.llm.generate(prompt)
        
        try:
            import json
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            return json.loads(response[json_start:json_end])
        except:
            return self._extract_key_points_simple(text, num_points)
    
    def _extract_key_points_simple(self, text: str, num_points: int) -> List[str]:
        """Simple heuristic-based key point extraction"""
        sentences = self._split_sentences(text)
        # Return first N sentences as fallback
        return sentences[:num_points]
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
