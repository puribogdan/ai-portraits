import google.generativeai as genai
import os
from dotenv import load_dotenv
from typing import List, Optional
from PIL import Image
import io
import tempfile

load_dotenv()
genai.configure(api_key=os.getenv('NANO_BANANA_API_KEY'))

class NanoBananaClient:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

    def generate_image(self, prompt: str, reference_images: List[Image.Image], num_candidates: int = 4) -> List[Image.Image]:
        if not os.getenv('NANO_BANANA_API_KEY'):
            return [Image.new('RGB', (512,512), color='gray') for _ in range(num_candidates)]
        
        # Save reference images to temp files for upload
        with tempfile.TemporaryDirectory() as tmpdir:
            uploaded_files = []
            for i, img in enumerate(reference_images):
                temp_path = f"{tmpdir}/ref_{i}.jpg"
                img.save(temp_path, 'JPEG')
                uploaded_files.append(genai.upload_file(temp_path))
            
            # Generate candidates - note: actual image gen API may vary; this is placeholder for experimental model
            candidates = []
            for _ in range(num_candidates):
                response = self.model.generate_content([prompt] + uploaded_files)
                # Parse response to image - stub as gray for now, as actual parsing depends on API response format
                # If response.parts[0].inline_data, convert to Image, etc.
                candidates.append(Image.new('RGB', (512,512), color='gray'))
            return candidates

    def save_image(self, img: Image.Image, path: str):
        img.save(path, 'JPEG')