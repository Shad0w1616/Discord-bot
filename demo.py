import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from music.models import Track
from music.playlists import PlaylistStore
from music.queue import MusicQueue
from music.storage import QueueStorage
from music.wave import WaveSession


DEMO_GUILD_ID = 1
DEMO_USER_ID = 1
OTHER_DEMO_USER_ID = 2


class DemoRecommendations:
    def __init__(self, tracks: list[Track]) -> None:
        self.tracks = tracks

    async def get_mix(self, _anchor: Track) -> list[Track]:
        return self.tracks


async def run_demo(directory: Path) -> None:
    tracks = [
        Track(title, f"https://example.invalid/tracks/{number}", DEMO_GUILD_ID, duration)
        for number, (title, duration) in enumerate(
            [("Night Signal", 214), ("City Lights", 187), ("Coastline", 202)], start=1
        )
    ]

    queue = MusicQueue()
    queue.add_many(tracks)
    queue_path = directory / "queues.json"
    await QueueStorage(queue_path).save(DEMO_GUILD_ID, queue.all())
    restored = await QueueStorage(queue_path).load(DEMO_GUILD_ID)
    print("Queue restored from JSON:", " -> ".join(track.title for track in restored))

    playlists = PlaylistStore(directory / "playlists.sqlite3")
    await playlists.execute("add", DEMO_GUILD_ID, DEMO_USER_ID, "Favorites", track=tracks[0])
    mine = await playlists.execute("list", DEMO_GUILD_ID, DEMO_USER_ID)
    other = await playlists.execute("list", DEMO_GUILD_ID, OTHER_DEMO_USER_ID)
    print("Personal playlists in SQLite:", mine)
    print("Another user's playlists:", other)

    wave = WaveSession(seed=tracks[0], limit=2)
    wave.add([wave.seed])
    recommendations = DemoRecommendations(tracks)
    print("Wave simulation:")
    while (track := await wave.next_track(recommendations)) is not None:
        wave.completed += 1
        print(f"  {wave.completed}/{wave.limit} {track.title} ({track.duration_formatted})")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="discord-music-demo-") as directory:
        asyncio.run(run_demo(Path(directory)))
