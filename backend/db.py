import os
import psycopg2
from typing import Optional, Dict, List
from contextlib import contextmanager

@contextmanager
def get_db_connection():
    database_url = os.getenv("DATABASE_URL", "postgresql://doppelganger:doppelganger_password@localhost:5432/doppelganger")
    
    conn = psycopg2.connect(database_url)
    try:
        yield conn
    finally:
        conn.close()

def insert_faces(faces: List[Dict]) -> None:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            for face in faces:
                bbox = face["bbox"]
                cursor.execute("""
                    INSERT INTO faces (face_id, image_file, bbox_x1, bbox_y1, bbox_x2, bbox_y2, det_score)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (face_id) DO UPDATE SET
                        image_file = EXCLUDED.image_file,
                        bbox_x1 = EXCLUDED.bbox_x1,
                        bbox_y1 = EXCLUDED.bbox_y1,
                        bbox_x2 = EXCLUDED.bbox_x2,
                        bbox_y2 = EXCLUDED.bbox_y2,
                        det_score = EXCLUDED.det_score""",
                    (face["face_id"], face["image_file"], bbox[0], bbox[1], bbox[2], bbox[3], face["det_score"])
                )
        conn.commit()

def get_face(face_id: int) -> Optional[Dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT face_id, image_file, bbox_x1, bbox_y1, bbox_x2, bbox_y2, det_score
                FROM faces
                WHERE face_id = %s""",
                (face_id,)
            )
            row = cursor.fetchone()
            
            if row is None:
                return None
            
            return {
                "face_id": row[0],
                "image_file": row[1],
                "bbox": [row[2], row[3], row[4], row[5]],
                "det_score": row[6]
            }
