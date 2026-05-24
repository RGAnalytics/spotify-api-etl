"""
Loading Engine: Idempotent Relational Storage Architecture
"""
import mysql.connector

class RelationalTargetLoader:
    def __init__(self, db_config):
        self.config = db_config

    def upsert_batch_records(self, processed_records):
        """
        Executes idempotent SQL batch sequences using transaction wrappers
        to completely eliminate data duplication risks across executions.
        """
        if not processed_records:
            return

        # Uses duplicate key checking to ensure data pipeline runs safely and repeatedly
        insert_query = """
        INSERT INTO spotify_tracks (track_name, artist, album, popularity, duration_minutes)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE popularity = VALUES(popularity);
        """
        
        connection = None
        try:
            connection = mysql.connector.connect(**self.config)
            cursor = connection.cursor()
            
            # Map dictionary frames to tuple matrices for quick batch execution
            execution_tuples = [
                (r['track_name'], r['artist'], r['album'], r['popularity'], r['duration_minutes'])
                for r in processed_records if r is not None
            ]
            
            if execution_tuples:
                cursor.executemany(insert_query, execution_tuples)
                connection.commit()
                for r in processed_records:
                    print(f"Successfully loaded database record: '{r['track_name']}' by {r['artist']}")
                
        except mysql.connector.Error as err:
            print(f"Relational storage system exception: {err}")
            if connection:
                connection.rollback() # Rollback transaction to prevent corrupt half-saves
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()