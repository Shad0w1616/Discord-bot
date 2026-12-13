from __future__ import annotations

import asyncio
import signal
import sys
import discord
from discord.ext import commands
from aiohttp import web
from pathlib import Path

from settings import settings
from services.voice import VoiceManager
from services.channel_policy import ChannelCommandTree
from music.playlists import PlaylistStore

from utils.logger import logger

def check_opus():

    if discord.opus.is_loaded():
        return


    discord.opus.load_opus(
        "libopus.so.0"
    )


    if not discord.opus.is_loaded():

        raise RuntimeError(
            "Opus loading failed"
        )
class DemoBot(commands.Bot):

    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.voice_states = True
        intents.members = True

        super().__init__(
            command_prefix=settings.COMMAND_PREFIX,
            intents=intents,
            tree_cls=ChannelCommandTree,
        )

        self.voice_manager = VoiceManager(self)
        self.playlists = PlaylistStore(settings.PLAYLISTS_DB_PATH)
        self._closing = False
        self.discord_ready = False

    async def setup_hook(self):
        await self.load_extension("cogs.music")
        await self.load_extension("cogs.admin")
        await self.load_extension("cogs.daily_victims")
        await self.load_extension("cogs.playlists")
        await self.load_extension("cogs.casino")

        logger.info("Loaded local demo commands: %s", [cmd.name for cmd in self.tree.get_commands()])

    async def login(self, token: str) -> None:
        raise RuntimeError("Discord login is disabled in this public build.")

    async def connect(self, *, reconnect: bool = True) -> None:
        raise RuntimeError("Discord gateway connections are disabled in this public build.")

    async def on_ready(self):
        self.discord_ready = True

        logger.info(
            f"Bot online: {self.user}"
        )

    async def close(self):
        if self._closing:
            return

        self._closing = True
        self.discord_ready = False

        logger.info(
            "Bot shutdown started"
        )

        await self.voice_manager.shutdown()
        await super().close()
bot = DemoBot()



async def shutdown():

    await bot.close()



def register_signals(stop: asyncio.Event):

    # Windows не поддерживает asyncio.add_signal_handler()
    if sys.platform == "win32":

        return


    loop = asyncio.get_running_loop()


    for sig in (
        signal.SIGINT,
        signal.SIGTERM
    ):

        loop.add_signal_handler(

            sig,

            stop.set

        )
async def health(request):
    if not bot.is_closed() and (bot.discord_ready or bot.is_ready()):
        return web.Response(
            status=200,
            text="OK"
        )

    return web.Response(
        status=503,
        text="Demo is not ready"
    )


async def start_health_server():
    app = web.Application()
    activity = Path(__file__).resolve().parent / "activity"
    if (activity / "index.html").is_file():
        async def casino_page(request):
            return web.FileResponse(activity / "index.html")

        app.router.add_get("/activity/", casino_page)
        app.router.add_static("/activity/", activity)

    app.router.add_get(
        "/health",
        health
    )

    runner = web.AppRunner(app)

    await runner.setup()

    site = web.TCPSite(
        runner,
        "127.0.0.1",
        8080
    )

    await site.start()

    logger.info(
        "Healthcheck server started on 127.0.0.1:8080"
    )

    return runner
async def main():
    stop = asyncio.Event()
    register_signals(stop)
    health_runner = await start_health_server()
    try:
        async with bot:
            await bot.setup_hook()
            bot.discord_ready = True
            await stop.wait()
    finally:
        await health_runner.cleanup()

if __name__ == "__main__":

    asyncio.run(
        main()
    )
