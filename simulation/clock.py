import asyncio
from datetime import datetime, timedelta
from typing import Optional

class SimulationClock:
    def __init__(self, speed: float = 1.0):
        self.speed = speed
        self.playing = False
        self._start_wall = None
        self._start_sim = None

    def play(self):
        self.playing = True
        self._start_wall = datetime.utcnow()
        if self._start_sim is None:
            self._start_sim = datetime.utcnow()

    def pause(self):
        self.playing = False

    def set_speed(self, speed: float):
        self.speed = speed

    def now(self) -> datetime:
        if not self.playing or self._start_sim is None:
            return self._start_sim or datetime.utcnow()
        elapsed_wall = (datetime.utcnow() - self._start_wall).total_seconds()
        return self._start_sim + timedelta(seconds=elapsed_wall * self.speed)

    async def tick(self, interval_sec: float = 1.0):
        while self.playing:
            await asyncio.sleep(interval_sec / self.speed if self.speed > 0 else 1)
