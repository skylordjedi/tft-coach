import time


class Ingestor:
    def __init__(self, client, storage):
        self.client = client
        self.storage = storage
    
    def new_match_ids(self, game_name, tag_line):
        account = self.client.get_account_by_riot_id(game_name, tag_line)
        print("account response:", account)
        puuid = account['puuid']
        match_ids = self.client.get_match_ids(puuid)
        for id in match_ids:
            if not self.storage.is_seen(id):
                match = self.client.get_match(id)
                self.storage.insert_match(match)
                print(f"inserted: {id}")
                time.sleep(0.5)
            else:
                print(f"skipped: {id}")

    def ingest_from_puuid(self, puuid):
        match_ids = self.client.get_match_ids(puuid)
        for id in match_ids:
            if not self.storage.is_seen(id):
                match = self.client.get_match(id)
                self.storage.insert_match(match)
                print(f"inserted: {id}")
                time.sleep(0.5)
            else:
                print(f"skipped: {id}")