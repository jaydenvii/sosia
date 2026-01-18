CREATE TABLE IF NOT EXISTS faces (
    face_id INTEGER PRIMARY KEY,
    image_file VARCHAR(255) NOT NULL,
    bbox_x1 REAL NOT NULL,
    bbox_y1 REAL NOT NULL,
    bbox_x2 REAL NOT NULL,
    bbox_y2 REAL NOT NULL,
    det_score REAL NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
