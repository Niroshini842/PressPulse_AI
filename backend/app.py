from fastapi import FastAPI, UploadFile, File, HTTPException
import shutil
import os
from pathlib import Path
import numpy as np

# Import the recommendation logic
# This will also initialize the CLIP model and load embeddings on startup
from recommend import get_recommendations

app = FastAPI()

# Directory to temporarily store uploaded images
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
def home():
    return {"message": "Fashion AI API Running"}

@app.post("/recommend")
async def recommend(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File provided is not an image.")
    
    temp_file_path = UPLOAD_DIR / file.filename
    try:
        # Save the uploaded file temporarily
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Call the existing recommendation engine logic
        recommendations = get_recommendations(str(temp_file_path))
        
        # Return the top 5 recommendations
        return {"recommendations": recommendations}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")
    
    finally:
        # Clean up the temporary file after processing
        if temp_file_path.exists():
            os.remove(temp_file_path)