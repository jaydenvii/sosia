from pathlib import Path
import numpy as np
import faiss
from PIL import Image
from insightface.app import FaceAnalysis
from db import insert_faces
import time

# Constants
PAINTINGS_DIR = Path("paintings") # TODO: revert this to paintings
OUTPUT_DIR = Path("preprocessed")
FAISS_INDEX_PATH = OUTPUT_DIR / "faces.index"
EMBEDDING_DIM = 512

# Initialize
face_app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
face_app.prepare(ctx_id=0) # TODO: edit det_size if the detection is wonky

index = faiss.IndexIDMap(faiss.IndexFlatIP(EMBEDDING_DIM))
metadata = []

start_time = time.time()

# Process paintings
face_index = 0
total_faces_processed = 0
for image_path in PAINTINGS_DIR.iterdir():
    if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        print(f"[WARNING] {image_path.name} is not a .jpg, .jpeg, or .png. Skipping.")
        continue

    try:
        image = Image.open(image_path).convert("RGB")
        image_np = np.array(image)
    except Exception as e:
        print(f"[WARNING] Failed to load {image_path.name}: {e}")
        continue

    faces = face_app.get(image_np) # TODO: adjust det_score if the detection is wonky
    num_faces = len(faces)
    total_faces_processed += len(faces)
    
    # Only want 1 face per painting
    if num_faces == 0:
        print(f"[DISCARDED] {image_path.name}: No faces detected")
        continue
    elif num_faces > 1:
        print(f"[DISCARDED] {image_path.name}: {num_faces} face(s) (exceeds limit of 1)")
        continue
    
    face = faces[0]
    embedding = face.normed_embedding.astype("float32")
    embedding_np = np.expand_dims(embedding, axis=0) # Restructures embedding to (1, 512) for FAISS
    
    index.add_with_ids(embedding_np, np.array([face_index], dtype="int64"))
    metadata.append({
        "face_id": face_index,
        "image_file": image_path.name,
        "bbox": face.bbox.tolist(), # [x1, y1, x2, y2]
        "det_score": float(face.det_score),
    })
    face_index += 1

    print(f"[OK] {image_path.name}: 1 face")

# Store results
faiss.write_index(index, str(FAISS_INDEX_PATH))
insert_faces(metadata)

end_time = time.time()
elapsed_time = end_time - start_time
print(f"Total faces processed: {total_faces_processed}")
print(f"Total faces indexed: {index.ntotal}")
print(f"Total faces discarded: {total_faces_processed - index.ntotal}")
print(f"Processing completed in {elapsed_time:.2f} seconds")
