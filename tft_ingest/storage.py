import duckdb
import json
from datetime import datetime, timezone

class Storage:
    def __init__(self, config: dict):
        self.config = config
        self.conn = duckdb.connect(config['DB_PATH'])
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS players (
                          puuid VARCHAR PRIMARY KEY,
                          game_name VARCHAR,
                          tag_line VARCHAR,
                          summoner_level INTEGER
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS raw_matches (
                            match_id VARCHAR PRIMARY KEY,
                            patch VARCHAR,
                            game_datetime TIMESTAMPTZ,
                            game_length DOUBLE,
                            queue_id INTEGER,
                            raw_json JSON
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS seen_matches (
                            match_id VARCHAR PRIMARY KEY,
                            ingested_at TIMESTAMPTZ
            )
        """)

    def is_seen(self, match_id):
        is_seen = self.conn.execute(
            "SELECT 1 FROM seen_matches where match_id = ?", [match_id]
        ).fetchone()
        return is_seen is not None

    def insert_match(self, match_data):

        match_id = match_data['metadata']['match_id']
        patch = match_data['info']['game_version']
        game_datetime = datetime.fromtimestamp(match_data['info']['game_datetime'] / 1000, tz=timezone.utc)
        game_length = match_data['info']['game_length']
        queue_id = match_data['info']['queue_id']
        raw_json = json.dumps(match_data)
        self.conn.execute(
            "INSERT INTO raw_matches (match_id, patch, game_datetime, game_length, queue_id, raw_json) VALUES (?, ?, ?, ?, ?, ?)",
            [match_id, patch, game_datetime, game_length, queue_id, raw_json]
        )

        ingested_at = datetime.now(timezone.utc)
        self.conn.execute(
            "INSERT INTO seen_matches (match_id, ingested_at) VALUES (?, ?)",
            [match_id, ingested_at]
        )
    
    def upsert_player(self, puuid, game_name, tag_line, summoner_level):
        self.conn.execute(
            "INSERT INTO players (puuid, game_name, tag_line, summoner_level) VALUES (?, ?, ?, ?) ON CONFLICT(puuid) DO NOT UPDATE SET game_name = excluded.game_name, tag_line = excluded.tag_line, summoner_level = excluded.summoner_levl"
            [puuid, game_name, tag_line, summoner_level]            
        )