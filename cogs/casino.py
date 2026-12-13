import discord
from discord import app_commands
from discord.ext import commands


class CasinoCommands(commands.Cog):
    @app_commands.command(name="casino", description="Открыть игровой автомат")
    async def casino(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(
            "Игровая активность отключена в демонстрационной сборке.", ephemeral=True
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(CasinoCommands())
