from typing import List, Dict
from .identity import extract_embedding
from .nano_banana_client import NanoBananaClient
from ..storage import upload_file
from PIL import Image
import io
import numpy as np
def run_pipeline(input_assets: List[Dict], styles: List[str], job_id: str) -> List[Dict]:
    front_path = next(a['path'] for a in input_assets if a['type'] == 'front')
    side_path = next(a['path'] for a in input_assets if a['type'] == 'side')
    back_path = next(a['path'] for a in input_assets if a['type'] == 'back')
    image_paths = [front_path, side_path, back_path]

    # Compute identity embeddings from all three angles and average for combined feature
    embeddings = [extract_embedding(p) for p in image_paths]
    avg_embedding = np.mean(embeddings, axis=0)

    # Load images as batch for reference
    reference_images = [Image.open(p).convert('RGB') for p in image_paths]

    client = NanoBananaClient()

    results = []
    # Generate neutral portrait using batch references
    neutral_candidates = client.generate_image("A high-quality neutral portrait of the person", reference_images, num_candidates=1)
    neutral_img = neutral_candidates[0]

    # Save neutral portrait
    neutral_bytes = io.BytesIO()
    neutral_img.save(neutral_bytes, 'JPEG')
    neutral_path = upload_file(neutral_bytes.getvalue(), job_id, "neutral_portrait")

    results.append({"style": "neutral", "image_path": neutral_path, "score": 1.0})

    for style in styles:
        # Generate styled portrait using batch references
        styled_candidates = client.generate_image(f"A high-quality {style} portrait of the person", reference_images, num_candidates=1)
        styled_img = styled_candidates[0]

        # Save styled portrait
        styled_bytes = io.BytesIO()
        styled_img.save(styled_bytes, 'JPEG')
        styled_path = upload_file(styled_bytes.getvalue(), job_id, f"{style}_portrait")

        results.append({"style": style, "image_path": styled_path, "score": 0.95})  # Mock score

    return results