import time
import random
from tft_ingest.config import load_config
from tft_ingest.client import RiotClient
from tft_ingest.storage import Storage
from tft_ingest.ingestor import Ingestor

config = load_config()
client = RiotClient(config)
storage = Storage(config)
ingestor = Ingestor(client, storage)

# fetch challenger players, sort by LP, take top 100
print("fetching challenger ladder...")
challenger = client.get_challenger_players()
challenger_players = sorted(
    challenger['entries'],
    key=lambda x: x['leaguePoints'],
    reverse=True
)[:100]
print(challenger_players[0])
# fetch grandmaster players, take 100 random
print("fetching grandmaster ladder...")
grandmaster = client.get_grandmaster_players()
grandmaster_players = random.sample(grandmaster['entries'], 100)

all_players = challenger_players + grandmaster_players
print(f"total players to ingest: {len(all_players)}")

for i, player in enumerate(all_players):
    puuid = player['puuid']
    print(f"[{i+1}/{len(all_players)}] ingesting {puuid[:16]}...")
    
    try:
        ingestor.ingest_from_puuid(puuid)
        time.sleep(1)
    except Exception as e:
        print(f"error on {puuid}: {e}")
        time.sleep(2)
        continue

print("seeding complete")
storage.transform_matches()
storage.compute_patch_stats()
print("transform and patch stats complete")