import os
from dotenv import load_dotenv

def load_config():

    load_dotenv()

    config = {
        "RIOT_API_KEY": os.getenv("RIOT_API_KEY"),
        "REGION": os.getenv("REGION"),
        "PLATFORM": os.getenv("PLATFORM"),
        "DB_PATH": os.getenv('DB_PATH'),
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
    }

    if not config["RIOT_API_KEY"]:
        raise ValueError("RIOT_API_KEY is not set — check your .env file")
    if not config["REGION"]:
        raise ValueError("REGION is not set — check your .env file")
    if not config["PLATFORM"]:
        raise ValueError("PLATFORM is not set — check your .env file")
    if not config["DB_PATH"]:
        raise ValueError("DB_PATH is not set — check your .env file")
    if not config['ANTHROPIC_API_KEY']:
        raise ValueError("ANTHROPIC_API_KEY is not set — check your .env file")
    
    return config