import pickle
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch
from pathlib import Path

# =========================
# LOAD SAVED EMBEDDINGS
# =========================

import os
embeddings_path = Path(__file__).parent / "embeddings" / "fashion_embeddings.pkl"

with open(embeddings_path, "rb") as f:
    embeddings, image_paths = pickle.load(f)
print(image_paths[0])

# =========================
# LOAD CLIP MODEL
# =========================

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

# =========================
# GPU SETUP
# =========================

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

print("Using Device:", device)

def get_recommendations(image_path: str, top_k: int = 5):
    # =========================
    # LOAD QUERY IMAGE
    # =========================
    query_image = Image.open(image_path).convert("RGB")

    # =========================
    # PROCESS QUERY IMAGE
    # =========================
    inputs = processor(
        images=query_image,
        return_tensors="pt"
    ).to(device)

    # =========================
    # GENERATE QUERY EMBEDDING
    # =========================
    with torch.no_grad():
        query_features = model.get_image_features(**inputs)

    query_embedding = query_features.cpu().numpy()

    # =========================
    # COMPUTE SIMILARITIES
    # =========================
    similarities = cosine_similarity(query_embedding, embeddings)

    # =========================
    # GET TOP MATCHES
    # =========================
    top_indices = similarities[0].argsort()[-top_k:][::-1]
    
    recommendation_paths = []
    for idx in top_indices:
        original_path = image_paths[idx]
        img_path = Path(original_path)
        # Using forward slashes for URLs/JSON paths
        recommendation_paths.append(str(img_path).replace("\\", "/"))

    return recommendation_paths