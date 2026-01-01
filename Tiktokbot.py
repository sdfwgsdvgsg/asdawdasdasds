import discord
import requests
import tempfile
import os
import re
import asyncio
import logging

# ================== DISABLE DISCORD LOGGING ==================
logging.getLogger("discord").setLevel(logging.CRITICAL)
logging.getLogger("discord.client").setLevel(logging.CRITICAL)
logging.getLogger("discord.gateway").setLevel(logging.CRITICAL)

# ================== ASCII BANNER ==================
print(r"""
 ______                       _ 
| ___ \                     | |
| |_/ / _ __  ___   __ _  __| |
| ___ \| '__|/ _ \ / _` |/ _` |
| |_/ /| |  |  __/| (_| | (_| |
\____/ |_|   \___| \__,_|\__,_|
                               
""")

# ================== CONFIG ==================
TOKEN = "MTQ1NjM1NDg1MjEzMjA5ODMwMQ.GIr0xn.ySkYER3_7hq0LgSva1kzWtR5Tmtik7zfrvSA7c"

TIKTOK_REGEX = re.compile(
    r"(https?:\/\/)?(www\.)?(tiktok\.com|vm\.tiktok\.com)\/.+",
    re.IGNORECASE
)

# ================== DISCORD SETUP ==================
intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

# ================== HELPERS ==================
def fetch_audio_url(tiktok_url: str) -> str:
    r = requests.get(
        "https://www.tikwm.com/api/",
        params={"url": tiktok_url},
        timeout=15
    )
    r.raise_for_status()
    return r.json()["data"]["music"]

async def send_mp3_to_user(user: discord.User, audio_url: str):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "tiktok.mp3")
        with open(path, "wb") as f:
            f.write(requests.get(audio_url).content)

        await user.send(
            content=":bread: Bread :bread:",
            file=discord.File(path)
        )

# ================== CONSOLE SENDER ==================
async def console_sender():
    await bot.wait_until_ready()

    while True:
        user_input = await asyncio.to_thread(
            input, "USER ID > "
        )

        if not user_input.strip():
            continue

        try:
            user_id = int(user_input.strip())
        except ValueError:
            continue

        link = await asyncio.to_thread(
            input, "TIKTOK URL > "
        )

        if not TIKTOK_REGEX.match(link):
            continue

        try:
            audio_url = fetch_audio_url(link)
            user = await bot.fetch_user(user_id)
            await send_mp3_to_user(user, audio_url)

            print("SUCCESS")
            await asyncio.sleep(0.5)
            os.system("cls")

        except Exception:
            pass

# ================== EVENTS ==================
@bot.event
async def on_ready():
    bot.loop.create_task(console_sender())

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if not isinstance(message.channel, discord.DMChannel):
        return

    content = message.content.strip()

    if not TIKTOK_REGEX.match(content):
        await message.channel.send(
            "hey there! this aint no valid link boi 😂 👉"
        )
        return

    try:
        audio_url = fetch_audio_url(content)
        await send_mp3_to_user(message.author, audio_url)
    except Exception:
        await message.channel.send("❌ failed to fetch audio")

# ================== RUN ==================
bot.run(TOKEN)
