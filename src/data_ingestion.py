"""
Ingestion Engine: High-Volume Ingestion with Chunked Text Processing
"""
import os

def stream_track_chunks(file_path, chunk_size=50):
    """
    Generator function representing chunk-based ingestion.
    Memory-efficient streaming prevents loading massive text logs entirely into RAM.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Source data asset missing at: {file_path}")
        
    chunk = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            clean_line = line.strip()
            # Accept any non-empty line as a searchable track name/phrase
            if clean_line:
                chunk.append(clean_line)
            if len(chunk) == chunk_size:
                yield chunk
                chunk = []
        if chunk:
            yield chunk