import pickle # TODO: replace pickle with an actual DB, probably PostgresSQL
from pathlib import Path
import numpy as np
import faiss
from PIL import Image
from insightface.app import FaceAnalysis
from multiprocessing import Pool, cpu_count
import os

# Constants
PAINTINGS_DIR = Path("test")
OUTPUT_DIR = Path("preprocessed")
FAISS_INDEX_PATH = OUTPUT_DIR / "faces.index"
METADATA_PATH = OUTPUT_DIR / "faces_metadata.pkl"
EMBEDDING_DIM = 512

# Global variable for worker process (one model per worker)
_face_app = None


def init_worker():
    """Initialize the face detection model once per worker process."""
    global _face_app
    _face_app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
    _face_app.prepare(ctx_id=0) # TODO: edit det_size if the detection is wonky


def process_image(image_path):
    """Process a single image and return face data."""
    global _face_app
    
    if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        print(f"[WARNING] {image_path.name} is not a .jpg, .jpeg, or .png. Skipping.")
        return None

    try:
        image = Image.open(image_path).convert("RGB")
        image_np = np.array(image)
    except Exception as e:
        print(f"[WARNING] Failed to load {image_path.name}: {e}")
        return None

    try:
        faces = _face_app.get(image_np) # TODO: adjust det_score if the detection is wonky
    except Exception as e:
        print(f"[WARNING] Failed to detect faces in {image_path.name}: {e}")
        return None
    
    face_data = []
    for face in faces:
        embedding = face.normed_embedding.astype("float32")
        face_data.append({
            "embedding": embedding,
            "image_file": image_path.name,
            "bbox": face.bbox.tolist(), # [x1, y1, x2, y2]
            "det_score": float(face.det_score),
        })
    
    print(f"[OK] {image_path.name}: {len(faces)} face(s)")
    return face_data


if __name__ == "__main__":
    # Collect all image paths
    image_paths = [
        p for p in PAINTINGS_DIR.iterdir()
        if p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    ]
    
    print(f"Processing {len(image_paths)} images using {cpu_count()} CPU cores...")
    
    # Process images in parallel
    with Pool(processes=cpu_count(), initializer=init_worker) as pool:
        results = pool.map(process_image, image_paths)
    
    # Filter out None results and flatten face data
    all_faces = []
    for result in results:
        if result:
            all_faces.extend(result)
    
    print(f"\nIndexing {len(all_faces)} faces...")
    
    # Build FAISS index and metadata
    index = faiss.IndexIDMap(faiss.IndexFlatIP(EMBEDDING_DIM))
    metadata = []
    
    for face_id, face_data in enumerate(all_faces):
        embedding = face_data["embedding"]
        embedding_np = np.expand_dims(embedding, axis=0) # Restructures embedding to (1, 512) for FAISS
        
        index.add_with_ids(embedding_np, np.array([face_id], dtype="int64"))
        metadata.append({
            "face_id": face_id,
            "image_file": face_data["image_file"],
            "bbox": face_data["bbox"],
            "det_score": face_data["det_score"],
        })
    
    # Store results
    OUTPUT_DIR.mkdir(exist_ok=True)
    faiss.write_index(index, str(FAISS_INDEX_PATH))
    with open(METADATA_PATH, "wb") as f:
        pickle.dump(metadata, f)
    
    print(f"Total faces indexed: {index.ntotal}")
