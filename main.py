import os
import asyncio
from audio_handler import AudioHandler
from ai_handler import AIHandler
from utils import load_config

async def main_async():
    config = load_config()
    google_api_key = config.get("GOOGLE_API_KEY")

    if not google_api_key:
        print("Error: GOOGLE_API_KEY not found in environment variables.")
        return

    audio_handler = AudioHandler()
    ai_handler = AIHandler(google_api_key)

    print("Starting Smart Lamp with Gemini Live API...")
    print("Speak naturally. Press Ctrl+C to stop.")

    await ai_handler.connect_live_session(audio_handler)

def main():
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\nStopping...")

if __name__ == "__main__":
    main()
