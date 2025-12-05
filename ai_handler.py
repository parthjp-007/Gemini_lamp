from google import genai
import os
import asyncio
import traceback

class AIHandler:
    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key, http_options={'api_version': 'v1alpha'})
        self.model_id = "gemini-2.0-flash-exp" # Or gemini-2.0-flash-exp
        self.config = {"response_modalities": ["AUDIO"]}

    async def connect_live_session(self, audio_handler):
        try:
            async with self.client.aio.live.connect(model=self.model_id, config=self.config) as session:
                print("Connected to Gemini Live API")
                
                # Start audio streams
                await audio_handler.start_input_stream()
                await audio_handler.start_output_stream()

                async def send_audio():
                    while True:
                        chunk = await audio_handler.get_audio_chunk()
                        if chunk:
                            await session.send(input={"data": chunk, "mime_type": "audio/pcm"}, end_of_turn=False)

                async def receive_audio():
                    async for response in session.receive():
                        if response.data:
                            await audio_handler.play_audio(response.data)
                        if response.text:
                            print(f"Model: {response.text}")

                # Run send and receive concurrently
                await asyncio.gather(send_audio(), receive_audio())

        except Exception as e:
            print(f"Error in live session: {e}")
            traceback.print_exc()
        finally:
            await audio_handler.stop()
