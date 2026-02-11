from .geoguessr import Geoguessr

async def setup(bot):
    await bot.add_cog(Geoguessr(bot))
