import os
import pickle
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
import torch
import numpy as np

# Load CLIP model
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

# GPU setup
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

print("Using Device:", device)

# Dataset path
dataset_path = "../dataset/sample_images"

# Store embeddings
embeddings = []
image_paths = []

# Process all images
for img_name in os.listdir(dataset_path):

    try:
        img_path = os.path.join(dataset_path, img_name)

        # Open image
        image = Image.open(img_path).convert("RGB")

        # Process image
        inputs = processor(images=image, return_tensors="pt").to(device)

        # Generate embedding
        with torch.no_grad():
            features = model.get_image_features(**inputs)

        # Convert to numpy
        embedding = features.cpu().numpy()

        embeddings.append(embedding)
        image_paths.append(img_path)

        print(f"Processed: {img_name}")

    except Exception as e:
        print(f"Error processing {img_name}: {e}")

# Convert embeddings
embeddings = np.vstack(embeddings)

# Save embeddings
with open("../embeddings/fashion_embeddings.pkl", "wb") as f:
    pickle.dump((embeddings, image_paths), f)

print("ALL EMBEDDINGS SAVED SUCCESSFULLY!")