import insightface
import onnxruntime as ort
import numpy as np
from typing import List, Tuple
from PIL import Image
import cv2

app = insightface.app.FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
app.prepare(ctx_id=0, det_size=(640,640))

def extract_embedding(img_path: str) -> np.ndarray:
    img = cv2.imread(img_path)
    faces = app.get(img)
    return faces[0].embedding if faces else np.zeros(512)

def compute_similarity(emb1: np.ndarray, emb2: np.ndarray) -> float:
    return np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))

def rank_candidates(ref_embeddings: List[np.ndarray], candidate_paths: List[str]) -> List[Tuple[str, float]]:
    avg_ref = np.mean(ref_embeddings, axis=0)
    return sorted([(path, compute_similarity(avg_ref, extract_embedding(path))) for path in candidate_paths], key=lambda x: x[1], reverse=True)