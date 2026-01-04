import pickle # TODO: replace pickle with an actual DB, probably PostgresSQL
from pathlib import Path
import numpy as np
import faiss
from PIL import Image
from insightface.app import FaceAnalysis

# Constants
PAINTINGS_DIR = Path("paintings")
OUTPUT_DIR = Path("preprocessed")
FAISS_INDEX_PATH = OUTPUT_DIR / "faces.index"
METADATA_PATH = OUTPUT_DIR / "faces_metadata.pkl"
EMBEDDING_DIM = 512

# Initialize InsightFace and FAISS
app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
app.prepare(ctx_id=0) # TODO: edit det_size if the detection is wonky

index = faiss.IndexIDMap(faiss.IndexFlatIP(EMBEDDING_DIM))
metadata = []

# Process paintings
face_index = 0
for image_path in PAINTINGS_DIR.iterdir():
    if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        print(f"[WARNING] {image_path.name} is not a .jpg, .jpeg, or .png. Skipping.")
        continue

    try:
        image = Image.open(image_path)
        image_np = np.array(image)
    except Exception as e:
        print(f"[WARNING] Failed to load {image_path.name}: {e}")
        continue

    faces = app.get(image_np) # TODO: adjust det_score if the detection is wonky
    for face in faces:
        embedding = face.normed_embedding.astype("float32")
        embedding_np = np.expand_dims(embedding, axis=0) # Restructures embedding to (1, 512) for FAISS
        face_id = face_index
        face_index += 1

        index.add_with_ids(embedding_np, np.array([face_id], dtype="int64"))
        metadata.append({
            "face_id": face_id,
            "image_file": image_path.name,
            "bbox": face.bbox.tolist(), # [x1, y1, x2, y2]
            "det_score": float(face.det_score),
        })

    print(f"[OK] {image_path.name}: {len(faces)} face(s)")

# Store results
faiss.write_index(index, str(FAISS_INDEX_PATH))
with open(METADATA_PATH, "wb") as f:
    pickle.dump(metadata, f)

print(f"Total faces indexed: {index.ntotal}")
