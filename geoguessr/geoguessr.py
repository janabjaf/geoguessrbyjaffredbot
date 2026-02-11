import discord
from redbot.core import commands, Config
import aiohttp
import asyncio
import random
import math

class Geoguessr(commands.Cog):
    """Play Geoguessr by guessing the country!"""

    def __init__(self, bot):
        self.bot = bot
        self.config = Config.get_conf(self, identifier=9876543210)
        default_global = {
            "google_maps_key": ""
        }
        self.config.register_global(**default_global)
        
        # Comprehensive list of locations covering many countries
        self.locations = [
            {"lat": 48.8566, "lng": 2.3522, "country": "France"},
            {"lat": 40.7128, "lng": -74.0060, "country": "USA"},
            {"lat": 35.6762, "lng": 139.6503, "country": "Japan"},
            {"lat": -33.8688, "lng": 151.2093, "country": "Australia"},
            {"lat": 51.5074, "lng": -0.1278, "country": "UK"},
            {"lat": 37.7749, "lng": -122.4194, "country": "USA"},
            {"lat": -22.9068, "lng": -43.1729, "country": "Brazil"},
            {"lat": 55.7558, "lng": 37.6173, "country": "Russia"},
            {"lat": 30.0444, "lng": 31.2357, "country": "Egypt"},
            {"lat": 41.9028, "lng": 12.4964, "country": "Italy"},
            {"lat": 52.5200, "lng": 13.4050, "country": "Germany"},
            {"lat": 40.4168, "lng": -3.7038, "country": "Spain"},
            {"lat": 1.3521, "lng": 103.8198, "country": "Singapore"},
            {"lat": 19.4326, "lng": -99.1332, "country": "Mexico"},
            {"lat": 28.6139, "lng": 77.2090, "country": "India"},
            {"lat": -33.9249, "lng": 18.4241, "country": "South Africa"},
            {"lat": 39.9042, "lng": 116.4074, "country": "China"},
            {"lat": 45.4215, "lng": -75.6972, "country": "Canada"},
            {"lat": -34.6037, "lng": -58.3816, "country": "Argentina"},
            {"lat": 38.7223, "lng": -9.1393, "country": "Portugal"},
            {"lat": 59.3293, "lng": 18.0686, "country": "Sweden"},
            {"lat": 59.9139, "lng": 10.7522, "country": "Norway"},
            {"lat": 60.1695, "lng": 24.9354, "country": "Finland"},
            {"lat": 55.6761, "lng": 12.5683, "country": "Denmark"},
            {"lat": 52.3676, "lng": 4.9041, "country": "Netherlands"},
            {"lat": 50.8503, "lng": 4.3517, "country": "Belgium"},
            {"lat": 47.3769, "lng": 8.5417, "country": "Switzerland"},
            {"lat": 48.2082, "lng": 16.3738, "country": "Austria"},
            {"lat": 44.4268, "lng": 26.1025, "country": "Romania"},
            {"lat": 42.6977, "lng": 23.3219, "country": "Bulgaria"},
            {"lat": 37.9838, "lng": 23.7275, "country": "Greece"},
            {"lat": 39.9334, "lng": 32.8597, "country": "Turkey"},
            {"lat": 33.3152, "lng": 44.3661, "country": "Iraq"},
            {"lat": 24.7136, "lng": 46.6753, "country": "Saudi Arabia"},
            {"lat": 25.2048, "lng": 55.2708, "country": "UAE"},
            {"lat": 3.1390, "lng": 101.6869, "country": "Malaysia"},
            {"lat": 13.7563, "lng": 100.5018, "country": "Thailand"},
            {"lat": 21.0285, "lng": 105.8542, "country": "Vietnam"},
            {"lat": 14.5995, "lng": 120.9842, "country": "Philippines"},
            {"lat": -6.2088, "lng": 106.8456, "country": "Indonesia"},
            {"lat": -15.7975, "lng": -47.8919, "country": "Brazil"},
            {"lat": -12.0464, "lng": -77.0428, "country": "Peru"},
            {"lat": -33.4489, "lng": -70.6693, "country": "Chile"},
            {"lat": 4.7110, "lng": -74.0721, "country": "Colombia"},
            {"lat": 10.4806, "lng": -66.9036, "country": "Venezuela"},
            {"lat": 18.5204, "lng": 73.8567, "country": "India"},
            {"lat": -1.2921, "lng": 36.8219, "country": "Kenya"},
            {"lat": 6.5244, "lng": 3.3792, "country": "Nigeria"},
            {"lat": 33.8869, "lng": 9.5375, "country": "Tunisia"},
            {"lat": 34.0522, "lng": -118.2437, "country": "USA"},
            {"lat": 53.3498, "lng": -6.2603, "country": "Ireland"},
            {"lat": 52.2297, "lng": 21.0122, "country": "Poland"},
            {"lat": 50.0755, "lng": 14.4378, "country": "Czech Republic"},
            {"lat": 47.4979, "lng": 19.0402, "country": "Hungary"},
            {"lat": 35.6895, "lng": 139.6917, "country": "Japan"},
            {"lat": 37.5665, "lng": 126.9780, "country": "South Korea"},
            {"lat": 1.3521, "lng": 103.8198, "country": "Singapore"},
            {"lat": -37.8136, "lng": 144.9631, "country": "Australia"},
            {"lat": -41.2865, "lng": 174.7762, "country": "New Zealand"},
        ]

    @commands.group()
    async def geo(self, ctx):
        """Geoguessr commands"""
        pass

    @geo.command()
    @commands.is_owner()
    async def setkey(self, ctx, key: str):
        """Set your Google Maps API Key for Street View images"""
        await self.config.google_maps_key.set(key)
        await ctx.send("Google Maps API Key set!")
        await ctx.message.delete()

    @geo.command()
    async def start(self, ctx):
        """Start a quick Geoguessr round! Guess the country."""
        key = await self.config.google_maps_key()
        if not key:
            return await ctx.send("Google Maps API Key is not set. Ask the bot owner to use `[p]geo setkey`.")

        location = random.choice(self.locations)
        lat, lng = location['lat'], location['lng']
        target_country = location['country']

        # Static Street View URL
        img_url = f"https://maps.googleapis.com/maps/api/streetview?size=640x640&location={lat},{lng}&fov=90&heading=235&pitch=10&key={key}"

        embed = discord.Embed(
            title="🌍 Which country is this?",
            description="You have 30 seconds to type the name of the country!",
            color=0x3498db
        )
        embed.set_image(url=img_url)
        await ctx.send(embed=embed)

        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel

        try:
            msg = await self.bot.wait_for('message', check=check, timeout=30.0)
            guess = msg.content.strip().lower()
            
            # Simple alias check for common names
            aliases = {
                "united states": "usa",
                "united states of america": "usa",
                "united kingdom": "uk",
                "england": "uk",
                "britain": "uk",
                "great britain": "uk",
                "south korea": "korea",
                "republic of korea": "korea",
                "uae": "united arab emirates",
                "emirates": "united arab emirates",
            }
            
            normalized_target = target_country.lower()
            # If guess is an alias, use the canonical name for comparison
            if guess in aliases:
                guess = aliases[guess]
            if normalized_target in aliases:
                normalized_target = aliases[normalized_target]

            if guess == normalized_target:
                result_embed = discord.Embed(
                    title="✅ Correct!",
                    description=f"You guessed it! It was **{target_country}**.",
                    color=0x2ecc71
                )
                await ctx.send(embed=result_embed)
            else:
                result_embed = discord.Embed(
                    title="❌ Wrong",
                    description=f"Better luck next time! The correct country was **{target_country}**.",
                    color=0xe74c3c
                )
                await ctx.send(embed=result_embed)

        except asyncio.TimeoutError:
            await ctx.send(f"Time's up! The country was **{target_country}**.")
