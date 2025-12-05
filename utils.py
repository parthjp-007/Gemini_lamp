import os
from dotenv import load_dotenv

def load_config():
    load_dotenv()
    return {
        "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
        "PICOVOICE_ACCESS_KEY": os.getenv("PICOVOICE_ACCESS_KEY")
    }
