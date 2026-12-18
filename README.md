# Discord Status Bot

A small Discord bot with `/check`, `/checklive`, `/bin`, `/ping`, `/status`,
`/help`, and `/about` slash commands. `/check` and `/checklive` use local
format and Luhn checks; they do not contact a payment service or verify whether
a card account exists. `/bin` returns public BIN/IIN metadata.

**Privacy:** Do not enter real payment card numbers in Discord. The response is
private (ephemeral), but command input is still sent through Discord. The bot
does not store or log the input.

## Requirements

- Python 3.10 or newer
- A Discord application and bot token

## Run locally

1. Create a bot application in the [Discord Developer Portal](https://discord.com/developers/applications),
   add a bot, and copy its token. Keep the token secret.
2. Copy `.env.example` to `.env` and set `DISCORD_BOT_TOKEN` to your bot token.
3. Install dependencies and start the bot:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   python main.py
   ```

4. Invite the bot to your server with the `bot` and `applications.commands`
   OAuth2 scopes. The `/check` command is synchronized when the bot starts.

Use `/check` followed by a 12–19 digit number. The command returns
`✅ Valid Format` when it passes Luhn, or `❌ Invalid Luhn` otherwise. This is
only a format/checksum check, not payment-card validation.
