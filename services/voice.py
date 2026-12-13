from __future__ import annotations

import discord

from music.player import MusicPlayer
from music.storage import QueueStorage
from settings import settings
from utils.logger import logger


class VoiceManager:
    """Управляет одним голосовым плеером на Discord-сервер."""

    def __init__(self, bot) -> None:
        self.bot = bot
        self.players: dict[int, MusicPlayer] = {}
        self.storage = QueueStorage(settings.QUEUE_STATE_PATH)

    async def connect(
        self,
        member: discord.Member,
        text_channel: discord.TextChannel,
    ) -> MusicPlayer:
        raise RuntimeError("Voice connections are disabled in the portfolio demo.")

    def get_player(self, guild_id: int) -> MusicPlayer | None:
        return self.players.get(guild_id)

    async def disconnect(self, guild_id: int) -> None:
        player = self.players.get(guild_id)
        if not player:
            return
        try:
            await player.shutdown()
        except Exception:
            logger.exception("Ошибка shutdown player")
        finally:
            self.players.pop(guild_id, None)

    async def shutdown(self) -> None:
        guilds = list(self.players)
        for guild_id in guilds:
            player = self.players[guild_id]
            try:
                await player.shutdown(preserve_queue=True)
            except Exception:
                logger.exception("Ошибка сохранения player guild=%s", guild_id)
            finally:
                self.players.pop(guild_id, None)
