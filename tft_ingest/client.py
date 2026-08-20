import httpx

class RiotClient:
    def __init__(self, config: dict):
        self.config = config
    
    def get_account_by_riot_id(self, game_name: str, tag_line:str):
        url = f"https://{self.config['REGION']}.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
        headers = {"X-Riot-Token": self.config['RIOT_API_KEY']}
        response = httpx.get(url, headers=headers)
        return response.json()

    def get_match_ids(self, puuid: str, count: int = 20, queue: int = 1090):
        url = f"https://{self.config['REGION']}.api.riotgames.com/tft/match/v1/matches/by-puuid/{puuid}/ids"
        headers = {"X-Riot-Token": self.config['RIOT_API_KEY']}
        params = {"count": count, "queue": queue}
        response = httpx.get(url, headers=headers, params=params)
        return response.json()

    def get_match(self, match_id: str):
        url =f"https://{self.config['REGION']}.api.riotgames.com/tft/match/v1/matches/{match_id}"
        headers = {"X-Riot-Token": self.config['RIOT_API_KEY']}
        response = httpx.get(url, headers=headers)
        return response.json()
    
    def get_summoner_by_puuid(self, puuid: str):
        url = f"https://{self.config['PLATFORM']}.api.riotgames.com/tft/summoner/v1/summoners/by-puuid/{puuid}"
        headers = {"X-Riot-Token": self.config['RIOT_API_KEY']}
        response = httpx.get(url, headers=headers)
        return response.json()

    def get_challenger_players(self):
        url =f"https://{self.config['PLATFORM']}.api.riotgames.com/tft/league/v1/challenger"
        headers = {"X-Riot-Token": self.config['RIOT_API_KEY']}
        response = httpx.get(url, headers=headers)
        return response.json()
    
    def get_grandmaster_players(self):
        url =f"https://{self.config['PLATFORM']}.api.riotgames.com/tft/league/v1/grandmaster"
        headers = {"X-Riot-Token": self.config['RIOT_API_KEY']}
        response = httpx.get(url, headers=headers)
        return response.json()

    def get_summoner_by_id(self, summonerId):
        url = f"https://{self.config['PLATFORM']}.api.riotgames.com/tft/summoner/v1/summoners/{summonerId}"
        headers = {"X-Riot-Token": self.config['RIOT_API_KEY']}
        response = httpx.get(url, headers=headers)
        return response.json()
