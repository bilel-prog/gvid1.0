#!/usr/bin/env python
"""
Example Client Script
Demonstrates how to use the PDF-to-Video API
"""

import requests
import json
import time
from pathlib import Path
import base64


class PDFToVideoClient:
    """Client for PDF-to-Video API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self) -> dict:
        """Check API health"""
        response = self.session.get(f"{self.base_url}/health")
        return response.json()
    
    def upload_pdf(self, pdf_path: Path) -> dict:
        """Upload PDF file"""
        with open(pdf_path, "rb") as f:
            files = {"file": f}
            response = self.session.post(
                f"{self.base_url}/api/v1/upload-pdf",
                files=files
            )
        
        return response.json()
    
    def generate_video(
        self,
        pdf_file: str = None,
        pdf_url: str = None,
        mode: str = "simple",
        voice_id: str = None,
        language: str = "en",
        duration_per_slide: float = 5.0,
        include_subtitles: bool = True
    ) -> dict:
        """
        Start video generation
        
        Args:
            pdf_file: Path to local PDF file
            pdf_url: URL to PDF file
            mode: 'simple', 'advanced', or 'talking_head'
            voice_id: ElevenLabs voice ID
            language: Language code
            duration_per_slide: Seconds per slide
            include_subtitles: Include subtitles in video
        """
        
        # Prepare PDF content
        pdf_content = None
        if pdf_file:
            with open(pdf_file, "rb") as f:
                pdf_content = base64.b64encode(f.read()).decode()
        
        payload = {
            "pdf_content": pdf_content,
            "pdf_url": pdf_url,
            "mode": mode,
            "language": language,
            "options": {
                "duration_per_slide": duration_per_slide,
                "include_subtitles": include_subtitles
            }
        }
        
        if voice_id:
            payload["voice_id"] = voice_id
        
        response = self.session.post(
            f"{self.base_url}/api/v1/generate-video",
            json=payload
        )
        
        return response.json()
    
    def get_job_status(self, job_id: str) -> dict:
        """Get job status"""
        response = self.session.get(f"{self.base_url}/api/v1/jobs/{job_id}")
        return response.json()
    
    def wait_for_completion(
        self,
        job_id: str,
        timeout_seconds: int = 600,
        poll_interval: int = 5
    ) -> dict:
        """
        Wait for job to complete
        
        Args:
            job_id: Job ID to monitor
            timeout_seconds: Maximum time to wait
            poll_interval: Seconds between status checks
        
        Returns:
            Final job status
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout_seconds:
            status = self.get_job_status(job_id)
            
            print(f"[{status['status']}] Progress: {status['progress']:.0f}% - {status['message']}")
            
            if status["status"] in ["completed", "failed", "cancelled"]:
                return status
            
            time.sleep(poll_interval)
        
        raise TimeoutError(f"Job {job_id} did not complete within {timeout_seconds} seconds")
    
    def download_video(
        self,
        job_id: str,
        output_path: Path
    ) -> Path:
        """
        Download generated video
        
        Args:
            job_id: Job ID
            output_path: Where to save video
        
        Returns:
            Path to downloaded file
        """
        response = self.session.get(
            f"{self.base_url}/api/v1/videos/{job_id}",
            stream=True
        )
        
        response.raise_for_status()
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        return output_path
    
    def cancel_job(self, job_id: str) -> dict:
        """Cancel a job"""
        response = self.session.delete(f"{self.base_url}/api/v1/jobs/{job_id}")
        return response.json()


def example_from_url():
    """Example: Generate video from PDF URL"""
    
    print("\n" + "="*60)
    print("Example 1: Generate Video from PDF URL")
    print("="*60 + "\n")
    
    client = PDFToVideoClient()
    
    # Check API health
    print("1. Checking API health...")
    health = client.health_check()
    print(f"   Status: {health['status']}")
    
    # Start video generation
    print("\n2. Starting video generation...")
    print("   PDF URL: https://arxiv.org/pdf/2310.05096.pdf")
    
    result = client.generate_video(
        pdf_url="https://arxiv.org/pdf/2310.05096.pdf",
        mode="simple",
        language="en",
        duration_per_slide=5.0
    )
    
    job_id = result["job_id"]
    print(f"   Job ID: {job_id}")
    print(f"   Status: {result['status']}")
    
    # Wait for completion
    print("\n3. Waiting for video generation...")
    final_status = client.wait_for_completion(job_id)
    
    if final_status["status"] == "completed":
        print(f"\n4. Downloading video...")
        output_file = Path("output") / f"video_{job_id}.mp4"
        client.download_video(job_id, output_file)
        print(f"   ✓ Video saved: {output_file}")
        print(f"   Duration: {final_status['duration_seconds']} seconds")
    else:
        print(f"\n✗ Video generation failed: {final_status.get('error_message')}")


def example_from_file():
    """Example: Generate video from local PDF file"""
    
    print("\n" + "="*60)
    print("Example 2: Generate Video from Local PDF File")
    print("="*60 + "\n")
    
    client = PDFToVideoClient()
    
    # Sample PDF path
    pdf_path = Path("examples/sample.pdf")
    
    if not pdf_path.exists():
        print(f"✗ Sample PDF not found: {pdf_path}")
        print("  Create a sample PDF first or use example_from_url()")
        return
    
    # Upload PDF
    print(f"1. Uploading PDF: {pdf_path}")
    upload_result = client.upload_pdf(pdf_path)
    print(f"   Pages: {upload_result['page_count']}")
    print(f"   Text length: {upload_result['total_text_length']} characters")
    
    # Generate video
    print("\n2. Starting video generation...")
    
    with open(pdf_path, "rb") as f:
        pdf_base64 = base64.b64encode(f.read()).decode()
    
    result = client.generate_video(
        pdf_file=str(pdf_path),
        mode="advanced",
        language="en",
        voice_id="21m00Tcm4TlvDq8ikWAM"  # Rachel voice
    )
    
    job_id = result["job_id"]
    print(f"   Job ID: {job_id}")
    
    # Monitor progress
    print("\n3. Monitoring progress...")
    final_status = client.wait_for_completion(job_id, timeout_seconds=900)
    
    if final_status["status"] == "completed":
        print(f"\n✓ Video generation completed!")
        print(f"   Duration: {final_status['duration_seconds']} seconds")
        
        # Download video
        output_file = Path("output") / f"presentation_{job_id}.mp4"
        print(f"\n4. Downloading video...")
        client.download_video(job_id, output_file)
        print(f"   ✓ Saved to: {output_file}")
    else:
        print(f"\n✗ Generation failed: {final_status.get('error_message')}")


def example_batch_processing():
    """Example: Process multiple PDFs"""
    
    print("\n" + "="*60)
    print("Example 3: Batch Processing Multiple PDFs")
    print("="*60 + "\n")
    
    client = PDFToVideoClient()
    
    urls = [
        "https://arxiv.org/pdf/2310.05096.pdf",
        "https://arxiv.org/pdf/2309.08581.pdf",
    ]
    
    job_ids = []
    
    # Start all jobs
    print("1. Starting video generation for multiple PDFs...")
    for i, url in enumerate(urls, 1):
        print(f"\n   [{i}/{len(urls)}] {url}")
        
        result = client.generate_video(
            pdf_url=url,
            mode="simple"
        )
        
        job_id = result["job_id"]
        job_ids.append(job_id)
        print(f"   Job ID: {job_id}")
    
    # Wait for all to complete
    print("\n2. Waiting for all jobs to complete...")
    
    completed = []
    for job_id in job_ids:
        try:
            final_status = client.wait_for_completion(job_id)
            if final_status["status"] == "completed":
                completed.append((job_id, final_status))
                print(f"✓ {job_id}: Completed ({final_status['duration_seconds']:.0f}s)")
            else:
                print(f"✗ {job_id}: {final_status['status']}")
        except TimeoutError:
            print(f"✗ {job_id}: Timeout")
    
    # Download all videos
    if completed:
        print(f"\n3. Downloading {len(completed)} videos...")
        output_dir = Path("output") / "batch"
        
        for job_id, status in completed:
            output_path = output_dir / f"video_{job_id}.mp4"
            client.download_video(job_id, output_path)
            print(f"   ✓ {output_path}")


def main():
    """Run examples"""
    
    print("\n" + "█"*60)
    print("█  PDF-to-Video API Client Examples")
    print("█"*60)
    
    try:
        # Try from URL first (easiest)
        example_from_url()
        
        # Try from file if available
        # example_from_file()
        
        # Try batch processing
        # example_batch_processing()
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Cannot connect to API")
        print("\nMake sure the API server is running:")
        print("  python src/api/main.py")
    
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()
