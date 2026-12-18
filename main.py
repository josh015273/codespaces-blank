import discord
import asyncio
import aiohttp
import os
from discord.ext import commands
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()
TOKEN = os.getenv('DISCORD_BOT_TOKEN')
CHANNEL_ID = int(os.getenv('STATUS_CHANNEL_ID', '0')) 

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

async def luhn_check(card_number: str) -> bool:
    """Validates a card number using the Luhn algorithm."""
    card_number = card_number.strip()
    digits = [int(d) for d in card_number if d.isdigit()]
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]
    total = sum(odd_digits)
    for n in even_digits:
        total += sum(divmod(n * 2, 10))
    return total % 10 == 0

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    await bot.tree.sync()  # Registers all slash commands like /check

@bot.tree.command(name="check", description="Check a credit card")
async def check(interaction: discord.Interaction, card: str):
    await interaction.response.send_message("Checking card...", ephemeral=True)
    
    # Remove spaces and dashes
    clean_card = "".join(card.split())
    
    if not clean_card.isdigit():
        await interaction.followup.send("Invalid card format.", ephemeral=True)
        return
        
    if len(clean_card) < 13 or len(clean_card) > 19:
        await interaction.followup.send("Card length invalid.", ephemeral=True)
        return

    is_valid_luhn = luhn_check(clean_card)
    
    response_msg = f"Card: `{clean_card}`\nLuhn Check: {'✅ Valid' if is_valid_luhn else '❌ Invalid'}"
    
    # TODO: Add live Stripe/Bin check logic here if you have an API key
    
    await interaction.followup.send(response_msg, ephemeral=True)

if __name__ == "__main__":
    bot.run(TOKEN)