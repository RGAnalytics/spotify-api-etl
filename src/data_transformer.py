"""
Transformation Engine: Schema Standardization and Metrics Engineering
"""
class AudioPayloadTransformer:
    def __init__(self):
        pass

    def validate_and_transform(self, raw_api_payload):
        """
        Executes structural validation checks and transforms data metrics.
        Converts track durations from milliseconds into scaled decimal minutes.
        """
        try:
            # Multi-layer schema validation and default value protection
            track_name = raw_api_payload.get('name', 'UNKNOWN_TRACK')
            artists = raw_api_payload.get('artists', [])
            artist_name = artists[0].get('name', 'UNKNOWN_ARTIST') if artists else 'UNKNOWN_ARTIST'
            album_name = raw_api_payload.get('album', {}).get('name', 'UNKNOWN_ALBUM')
            popularity = raw_api_payload.get('popularity', 0)
            
            # Mathematical transformation: scaling durations safely to decimal minutes
            duration_ms = raw_api_payload.get('duration_ms', 0)
            duration_minutes = round(duration_ms / 60000.0, 2) if duration_ms > 0 else 0.0

            # Structural normalization filter (drop incomplete records)
            if not track_name or artist_name == 'UNKNOWN_ARTIST':
                return None  

            return {
                'track_name': track_name,
                'artist': artist_name,
                'album': album_name,
                'popularity': int(popularity),
                'duration_minutes': float(duration_minutes)
            }
        except Exception as err:
            print(f"Schema transformation anomaly encountered: {err}")
            return None