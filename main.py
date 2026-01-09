from fastapi import FastAPI, File, UploadFile, HTTPException
import pickle # TODO: replace pickle with an actual DB, probably PostgresSQL
from pathlib import Path
import numpy as np
import faiss
from PIL import Image
from insightface.app import FaceAnalysis
import io

# Constants
OUTPUT_DIR = Path("preprocessed")
FAISS_INDEX_PATH = OUTPUT_DIR / "faces.index"
METADATA_PATH = OUTPUT_DIR / "faces_metadata.pkl"
EMBEDDING_DIM = 512

# Initialze
app = FastAPI()

face_app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
face_app.prepare(ctx_id=0) # TODO: edit det_size if the detection is wonky

faiss_index = faiss.read_index(str(FAISS_INDEX_PATH))
with open(METADATA_PATH, "rb") as f:
    metadata = pickle.load(f)

# TODO: comment this endpoint
@app.post("/search")
async def search(file: UploadFile = File(...)):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png"}:
        raise HTTPException(status_code=400, detail="File must be a .jpg, .jpeg, or .png image")
    
    try:
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))
        image_np = np.array(image)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to process image: {str(e)}")
    
    faces = face_app.get(image_np)
    if len(faces) == 0:
        raise HTTPException(status_code=422, detail="No faces detected in the uploaded image")
    
    face = faces[0] # Use the strongest face
    embedding = face.normed_embedding.astype("float32")
    embedding_np = np.expand_dims(embedding, axis=0)
    
    distance, indices = faiss_index.search(embedding_np, 1)
    idx = indices[0, 0]
    face_metadata = metadata[idx]

    return { # TODO: clean up the return
        "distance": float(distance),
        "image_file": face_metadata["image_file"],
        "bbox": face_metadata["bbox"],
        "det_score": face_metadata["det_score"],
        "query_bbox": face.bbox.tolist(),
        "query_det_score": float(face.det_score)
    }
