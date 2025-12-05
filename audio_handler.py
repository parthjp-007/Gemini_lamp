import pyaudio
import asyncio
import queue
import sys

class AudioHandler:
    def __init__(self):
        self.pyaudio = pyaudio.PyAudio()
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 24000 # Gemini Live often uses 24kHz or 16kHz
        self.chunk_size = 1024
        
        self.input_stream = None
        self.output_stream = None
        self.audio_queue = asyncio.Queue()
        self.running = False

    async def start_input_stream(self):
        self.running = True
        loop = asyncio.get_event_loop()
        self.input_stream = self.pyaudio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk_size,
            stream_callback=self._input_callback
        )
        self.input_stream.start_stream()

    def _input_callback(self, in_data, frame_count, time_info, status):
        if self.running:
            # We need to put data into the queue in a thread-safe way for the async loop
            try:
                self.audio_queue.put_nowait(in_data)
            except asyncio.QueueFull:
                pass
        return (None, pyaudio.paContinue)

    async def get_audio_chunk(self):
        return await self.audio_queue.get()

    async def start_output_stream(self):
        self.output_stream = self.pyaudio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            output=True,
            frames_per_buffer=self.chunk_size
        )
        self.output_stream.start_stream()

    async def play_audio(self, data):
        if self.output_stream and self.output_stream.is_active():
            # Running blocking write in executor to avoid blocking the event loop
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.output_stream.write, data)

    async def stop(self):
        self.running = False
        if self.input_stream:
            self.input_stream.stop_stream()
            self.input_stream.close()
        if self.output_stream:
            self.output_stream.stop_stream()
            self.output_stream.close()
        self.pyaudio.terminate()
