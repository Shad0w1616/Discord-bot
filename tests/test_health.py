import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import app
from cogs.playlists import PlaylistCommands


class HealthTests(unittest.IsolatedAsyncioTestCase):
    async def test_health_requires_application_readiness(self):
        for ready, closed, status in [(False, False, 503), (True, False, 200), (True, True, 503)]:
            with patch.object(app, 'bot', SimpleNamespace(discord_ready=False, is_ready=Mock(return_value=ready), is_closed=Mock(return_value=closed))):
                self.assertEqual((await app.health(None)).status, status)

    async def test_health_server_starts_without_activity_files(self):
        with TemporaryDirectory() as root:
            with patch.object(app, "__file__", str(Path(root) / "app.py")), patch.object(app.web, "TCPSite") as site:
                site.return_value.start = AsyncMock()
                runner = await app.start_health_server()
                try:
                    self.assertIsNotNone(runner.app.router.resolve)
                    paths = {route.resource.canonical for route in runner.app.router.routes()}
                    self.assertEqual(paths, {"/health"})
                    site.return_value.start.assert_awaited_once()
                finally:
                    await runner.cleanup()

    async def test_playlist_group_registers_all_commands(self):
        bot = app.DemoBot()
        try:
            await bot.add_cog(PlaylistCommands(bot))
            group = bot.tree.get_command('playlist')
            self.assertEqual({c.name for c in group.commands}, {'create', 'list', 'show', 'play', 'remove', 'delete'})
        finally:
            await bot.close()
