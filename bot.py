import os
import discord
from discord.ext import commands
from deep_translator import GoogleTranslator
from dotenv import load_dotenv  # This loads the hidden .env file

# Load the secret tokens from the .env file
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

# Setup bot intents
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Define the languages you want to translate into
LANGUAGES = {
    'es': '🇲🇽',  # Spanish
    'pt': '🇧🇷',  # Portuguese
    'ru': '🇷🇺',  # Russian
    'tr': '🇹🇷',  # Turkish
    'ar': '🇸🇦'   # Arabic
}

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name} and actively watching for messages...")

@bot.event
async def on_message(message):
    # Ignore messages sent by bots (including itself)
    if message.author.bot:
        return

    # Check if the message has text content
    if message.content:
        print(f"Processing message: {message.content}")
        
        # Start the text stack with the original English message
        translated_stack = f"**Original:** {message.content}\n"
        
        # Translate into each target language and add to the stack
        for lang_code, flag in LANGUAGES.items():
            try:
                translated_text = GoogleTranslator(source='en', target=lang_code).translate(message.content)
                translated_stack += f"{flag} {translated_text}\n"
            except Exception as e:
                print(f"Error translating to {lang_code}: {e}")
                continue

        # Send the finalized, stacked message to your destination channel via Webhook
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                webhook = discord.Webhook.from_url(WEBHOOK_URL, session=session)
                await webhook.send(
                    content=translated_stack,
                    username=message.author.display_name,
                    avatar_url=message.author.display_avatar.url
                )
        except Exception as e:
            print(f"Failed to send webhook message: {e}")

    await bot.process_commands(message)

# Run the bot securely using the token from the .env file
if TOKEN:
    bot.run(TOKEN)
else:
    print("Error: DISCORD_TOKEN not found in .env file.")