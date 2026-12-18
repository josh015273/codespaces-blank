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

def luhn_check(card_number: str) -> bool:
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
    await bot.tree.sync()
    print('Slash commands synchronized.')

@bot.tree.command(name="ping", description="Check the bot's latency")
async def ping(interaction: discord.Interaction):
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(
        f'Pong! Bot latency: {latency_ms} ms',
        ephemeral=True,
    )

@bot.tree.command(name="status", description="Show the bot status")
async def status(interaction: discord.Interaction):
    await interaction.response.send_message(
        f'Online: {bot.user.mention if bot.user else "Unknown"}\n'
        f'Servers: {len(bot.guilds)}',
        ephemeral=True,
    )

@bot.tree.command(name="help", description="List available slash commands")
async def help_command(interaction: discord.Interaction):
    await interaction.response.send_message(
        '**Available commands**\n'
        '`/check` - Validate a card number with the Luhn checksum\n'
        '`/checklive` - Run a safe local format/Luhn check\n'
        '`/bin` - Look up public metadata for a BIN/IIN\n'
        '`/ping` - Check bot latency\n'
        '`/status` - Show bot and server status\n'
        '`/help` - Show this command list\n'
        '`/about` - Learn what this bot does',
        ephemeral=True,
    )

@bot.tree.command(name="about", description="About this bot")
async def about(interaction: discord.Interaction):
    await interaction.response.send_message(
        'This bot provides safe Discord utility commands and local '
        'Luhn-format checks. It does not perform live card checks, '
        'store card numbers, or verify that payment accounts exist.',
        ephemeral=True,
    )

@bot.tree.command(name="check", description="Check a credit card")
async def check(interaction: discord.Interaction, card: str):
    await interaction.response.send_message("Checking card...", ephemeral=True)
    
    # Remove spaces and dashes
    clean_card = "".join(card.split()).replace("-", "")
    
    if not clean_card.isdigit():
        await interaction.followup.send("Invalid card format.", ephemeral=True)
        return
        
    if len(clean_card) < 13 or len(clean_card) > 19:
        await interaction.followup.send("Card length invalid.", ephemeral=True)
        return

    is_valid_luhn = luhn_check(clean_card)
    
    response_msg = f"Luhn Check: {'✅ Valid' if is_valid_luhn else '❌ Invalid'}"
    
    await interaction.followup.send(response_msg, ephemeral=True)

@bot.tree.command(name="checklive", description="Run a safe local card format check")
async def checklive(interaction: discord.Interaction, card: str):
    clean_card = "".join(card.split()).replace("-", "")

    if not clean_card.isdigit():
        await interaction.response.send_message(
            "Invalid card format. No live or payment-system check was performed.",
            ephemeral=True,
        )
        return

    if len(clean_card) < 13 or len(clean_card) > 19:
        await interaction.response.send_message(
            "Card length invalid. No live or payment-system check was performed.",
            ephemeral=True,
        )
        return

    is_valid_luhn = luhn_check(clean_card)
    await interaction.response.send_message(
        f"Local Luhn result: {'Valid format' if is_valid_luhn else 'Invalid format'}\n"
        "This does not verify a live card or payment account.",
        ephemeral=True,
    )

@bot.tree.command(name="bin", description="Look up public BIN/IIN metadata")
async def bin_lookup(interaction: discord.Interaction, bin_number: str):
    clean_bin = "".join(bin_number.split()).replace("-", "")

    if not clean_bin.isdigit() or len(clean_bin) < 6 or len(clean_bin) > 8:
        await interaction.response.send_message(
            "Enter 6 to 8 digits for the BIN/IIN.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(ephemeral=True)

    try:
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(
                f"https://lookup.binlist.net/{clean_bin}",
                headers={"Accept": "application/json"},
            ) as response:
                if response.status == 404:
                    await interaction.followup.send(
                        "No public metadata was found for that BIN/IIN.",
                        ephemeral=True,
                    )
                    return
                if response.status != 200:
                    await interaction.followup.send(
                        f"BIN lookup failed with HTTP status {response.status}.",
                        ephemeral=True,
                    )
                    return
                data = await response.json()
    except aiohttp.ClientError:
        await interaction.followup.send(
            "Could not reach the BIN lookup service.",
            ephemeral=True,
        )
        return

    scheme = data.get("scheme") or "Unknown"
    card_type = data.get("type") or "Unknown"
    brand = data.get("brand") or "Unknown"
    prepaid = data.get("prepaid")
    prepaid_text = "Unknown" if prepaid is None else ("Yes" if prepaid else "No")
    country = data.get("country") or {}
    country_name = country.get("name") or "Unknown"
    bank = data.get("bank") or {}
    bank_name = bank.get("name") or "Unknown"

    await interaction.followup.send(
        f"**BIN/IIN:** `{clean_bin}`\n"
        f"**Scheme:** {scheme}\n"
        f"**Type:** {card_type}\n"
        f"**Brand:** {brand}\n"
        f"**Prepaid:** {prepaid_text}\n"
        f"**Country:** {country_name}\n"
        f"**Bank:** {bank_name}",
        ephemeral=True,
    )

if __name__ == "__main__":
    bot.run(TOKEN)