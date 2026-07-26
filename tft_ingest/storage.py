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
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS participants (
                            match_id VARCHAR,
                            puuid VARCHAR,
                            placement INTEGER,
                            level INTEGER,
                            last_round INTEGER,
                            gold_left INTEGER,
                            players_eliminated INTEGER,
                            total_damage_to_players INTEGER,
                            win BOOLEAN,
                            PRIMARY KEY (match_id, puuid)
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS participants_traits (
                            match_id VARCHAR,
                            puuid VARCHAR,
                            trait_name VARCHAR,
                            num_units INTEGER,
                            style INTEGER,
                            tier_current INTEGER,
                            tier_total INTEGER,
                            PRIMARY KEY (match_id, puuid, trait_name)
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS participants_units (
                            match_id VARCHAR,
                            puuid VARCHAR,
                            character_id VARCHAR,
                            rarity INTEGER,
                            tier INTEGER,
                            PRIMARY KEY (match_id, puuid, character_id)
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS participants_units_items (
                            match_id VARCHAR,
                            puuid VARCHAR,
                            character_id VARCHAR,
                            item_name VARCHAR,
                            PRIMARY KEY (match_id, puuid, character_id, item_name)
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS transformed_matches (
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
            "INSERT INTO players (puuid, game_name, tag_line, summoner_level) VALUES (?, ?, ?, ?) ON CONFLICT(puuid) DO UPDATE SET game_name = excluded.game_name, tag_line = excluded.tag_line, summoner_level = excluded.summoner_level",
            [puuid, game_name, tag_line, summoner_level]            
        )
    
    def transform_matches(self):
        rows = self.conn.execute("""
            SELECT match_id, raw_json 
            FROM raw_matches 
            WHERE match_id NOT IN (SELECT match_id FROM transformed_matches)
        """).fetchall()

        for row in rows:
            match_id = row[0]
            data = json.loads(row[1])

            for participant in data['info']['participants']:
                puuid = participant['puuid']


                self.conn.execute(
                    "INSERT OR IGNORE INTO participants VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [match_id, puuid, participant['placement'], participant['level'],
                    participant['last_round'], participant['gold_left'],
                    participant['players_eliminated'], participant['total_damage_to_players'],
                    participant['win']]
                )

                for trait in participant['traits']:
                    self.conn.execute(
                        "INSERT OR IGNORE INTO participants_traits VALUES (?, ?, ?, ?, ?, ?, ?)",
                        [match_id, puuid, trait['name'], trait['num_units'],
                        trait['style'], trait['tier_current'], trait['tier_total']]
                    )

                for unit in participant['units']:
                    self.conn.execute(
                        "INSERT OR IGNORE INTO participants_units VALUES (?, ?, ?, ?, ?)",
                        [match_id, puuid, unit['character_id'], unit['rarity'], unit['tier']]
                    )
                    for item in unit['itemNames']:
                        self.conn.execute(
                            "INSERT OR IGNORE INTO participants_units_items VALUES (?, ?, ?, ?)",
                            [match_id, puuid, unit['character_id'], item]
                        )

            self.conn.execute(
                "INSERT INTO transformed_matches (match_id, ingested_at) VALUES (?, ?)",
                [match_id, datetime.now(timezone.utc)]
            )
            print(f"transformed: {match_id}")