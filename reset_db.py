from tft_ingest.config import load_config
from tft_ingest.storage import Storage
import duckdb

config = load_config()
conn = duckdb.connect(config['DB_PATH'])

conn.execute("DELETE FROM raw_matches")
conn.execute("DELETE FROM seen_matches")
conn.execute("DELETE FROM transformed_matches")
conn.execute("DELETE FROM participants")
conn.execute("DELETE FROM participants_traits")
conn.execute("DELETE FROM participants_units")
conn.execute("DELETE FROM participants_units_items")
conn.execute("DELETE FROM patch_trait_stats")
conn.execute("DELETE FROM patch_unit_stats")
conn.commit()

print("database reset complete")

conn.execute("ALTER TABLE raw_matches ADD COLUMN set_number INTEGER")
conn.commit()
print("column added")