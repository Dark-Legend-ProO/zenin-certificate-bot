import discord
from discord.ext import commands
from playwright.async_api import async_playwright
import json
import os

# -----------------------------
# Load Config
# -----------------------------
with open("config.json", "r") as f:
    config = json.load(f)

TOKEN = os.getenv("TOKEN") or config["TOKEN"]
GUILD_ID = config["GUILD_ID"]
MEMBER_ROLE_ID = config["MEMBER_ROLE_ID"]
CHANNEL_ID = config["CHANNEL_ID"]

# -----------------------------
# Discord Bot
# -----------------------------
intents = discord.Intents.default()
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print("=" * 40)
    print(f"Logged in as {bot.user}")
    print("Zenin Certificate Bot Ready!")
    print("=" * 40)

# -----------------------------
# Generate Certificate
# -----------------------------
async def generate_certificate(name: str):
    os.makedirs("output", exist_ok=True)

    output_file = os.path.join("output", f"{name}.png")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        page = await browser.new_page(
            viewport={"width": 1920, "height": 1080}
        )

        html_path = "file://" + os.path.abspath("cert/index.html")

        await page.goto(html_path)

        await page.fill("#input-name", name)

        await page.wait_for_timeout(500)

        await page.locator("#render-area").screenshot(
            path=output_file
        )

        await browser.close()

    return output_file

# -----------------------------
# Member Role Detection
# -----------------------------
@bot.event
async def on_member_update(before, after):
    before_roles = {role.id for role in before.roles}
    after_roles = {role.id for role in after.roles}

    if MEMBER_ROLE_ID not in before_roles and MEMBER_ROLE_ID in after_roles:

        print(f"{after.display_name} became a member!")

        image = await generate_certificate(after.display_name)

        channel = bot.get_channel(1533326801055514776)

        if channel:
            await channel.send(
                content=f"🎉 Congratulations {after.mention}! Welcome to the ZN Clan.",
                file=discord.File(image)
            )

# -----------------------------
# Start Bot
# -----------------------------
print("TOKEN EXISTS:", bool(TOKEN))
print("TOKEN LENGTH:", len(TOKEN) if TOKEN else 0)
print("TOKEN STARTS:", TOKEN[:5] if TOKEN else "NONE")

try:
    bot.run(TOKEN.strip())
except Exception:
    import traceback
    traceback.print_exc()
