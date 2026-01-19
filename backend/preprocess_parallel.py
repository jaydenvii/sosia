from pathlib import Path
import numpy as np
import faiss
from PIL import Image
from insightface.app import FaceAnalysis
from db import insert_faces
from multiprocessing import Pool, cpu_count
import time

# Constants
PAINTINGS_DIR = Path("paintings")
OUTPUT_DIR = Path("preprocessed")
FAISS_INDEX_PATH = OUTPUT_DIR / "faces.index"
EMBEDDING_DIM = 512

# Global worker
_face_app = None

def init_worker():
    global _face_app
    _face_app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
    _face_app.prepare(ctx_id=0) # TODO: edit det_size if the detection is wonky

def process_image(image_path):
    global _face_app
    
    if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        print(f"[WARNING] {image_path.name} is not a .jpg, .jpeg, or .png. Skipping.")
        return {"face_data": None, "num_faces": 0}

    try:
        image = Image.open(image_path).convert("RGB")
        image_np = np.array(image)
    except Exception as e:
        print(f"[WARNING] Failed to load {image_path.name}: {e}")
        return {"face_data": None, "num_faces": 0}

    faces = _face_app.get(image_np) # TODO: adjust det_score if the detection is wonky
    num_faces = len(faces)
    
    # Only want 1 face per painting
    if num_faces == 0:
        print(f"[DISCARDED] {image_path.name}: No faces detected")
        return {"face_data": None, "num_faces": 0}
    elif num_faces > 1:
        print(f"[DISCARDED] {image_path.name}: {num_faces} face(s) (exceeds limit of 1)")
        return {"face_data": None, "num_faces": num_faces}

    face = faces[0]
    embedding = face.normed_embedding.astype("float32")
    face_data = {
        "embedding": embedding,
        "image_file": image_path.name,
        "bbox": face.bbox.tolist(), # [x1, y1, x2, y2]
        "det_score": float(face.det_score),
    }
    
    print(f"[OK] {image_path.name}: 1 face")
    return {"face_data": face_data, "num_faces": num_faces}

if __name__ == "__main__":
    start_time = time.time()
    
    image_paths = [p for p in PAINTINGS_DIR.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    
    # Process images in parallel
    with Pool(processes=3, initializer=init_worker) as pool:
        results = pool.map(process_image, image_paths)
    
    # Filter results and build FAISS index and metadata
    all_faces = []
    total_faces_processed = 0
    for result in results:
        total_faces_processed += result["num_faces"]
        if result["face_data"]:
            all_faces.append(result["face_data"])
        
    index = faiss.IndexIDMap(faiss.IndexFlatIP(EMBEDDING_DIM))
    metadata = []
    
    for face_index, face_data in enumerate(all_faces):
        embedding = face_data["embedding"]
        embedding_np = np.expand_dims(embedding, axis=0) # Restructures embedding to (1, 512) for FAISS
        
        index.add_with_ids(embedding_np, np.array([face_index], dtype="int64"))
        metadata.append({
            "face_id": face_index,
            "image_file": face_data["image_file"],
            "bbox": face_data["bbox"],
            "det_score": face_data["det_score"],
        })
    
    # Store results
    faiss.write_index(index, str(FAISS_INDEX_PATH))
    insert_faces(metadata)
    
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Total faces processed: {total_faces_processed}")
    print(f"Total faces indexed: {index.ntotal}")
    print(f"Processing completed in {elapsed_time:.2f} seconds")
