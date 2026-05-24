"""
Central Pipeline Orchestrator with API Query Fallback Mechanics
"""
import os
import time
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from src.data_ingestion import stream_track_chunks
from src.data_transformer import AudioPayloadTransformer
from src.database_loader import RelationalTargetLoader

# Active database parameter matrix
CONFIG_DB = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'Root',
    'database': 'spotify_db'
}

def run_pipeline():
    client_id = os.getenv('SPOTIFY_CLIENT_ID', '541318d201544530a1fa9ac238bd0978')
    client_secret = os.getenv('SPOTIFY_CLIENT_SECRET', '44fb7acba3a4478a90fc0ae3e1a696ec')
    
    auth_manager = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
    sp = spotipy.Spotify(auth_manager=auth_manager)
    
    transformer = AudioPayloadTransformer()
    loader = RelationalTargetLoader(CONFIG_DB)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Dynamically maps straight to your data subfolder inside VS Code
    source_log = os.path.join(script_dir, "data", "Spotify_tracks.txt")
    
    print("Initiating Memory-Profiled Spotify ETL Pipeline Execution...\n")
    
    try:
        for raw_chunk in stream_track_chunks(source_log, chunk_size=50):
            processed_batch = []
            
            for track_phrase in raw_chunk:
                try:
                    print(f"Querying Spotify API Endpoint for: '{track_phrase}'")
                    
                    # API Egress: Query Spotify database to find the best metadata match
                    search_results = sp.search(q=track_phrase, type='track', limit=1)
                    tracks_found = search_results.get('tracks', {}).get('items', [])
                    
                    if not tracks_found:
                        print(f"--> Warning: No catalog match found on Spotify for query [{track_phrase}]")
                        continue
                        
                    # Extract the top item matching the query string
                    raw_payload = tracks_found[0]
                    
                    # Pass the payload directly into the normalization transformer
                    validated_record = transformer.validate_and_transform(raw_payload)
                    if validated_record:
                        processed_batch.append(validated_record)
                        
                    time.sleep(0.1)  # Micro-throttle rate limit safety
                    
                except Exception as e:
                    print(f"Error skipping query track execution context for [{track_phrase}]: {e}")
            
            # Load batch records safely using idempotent constraints
            loader.upsert_batch_records(processed_batch)
            
        print("\nETL Pipeline Sequence Executed Successfully.")
    except FileNotFoundError as fnf:
        print(f"CRITICAL: Ingestion aborted. File missing: {fnf}")

if __name__ == "__main__":
    run_pipeline()