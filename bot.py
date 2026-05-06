import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import os
from dotenv import load_dotenv
import asyncio
from datetime import datetime

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE = "https://api.themoviedb.org/3"
TMDB_IMAGE = "https://image.tmdb.org/t/p/w500"

# ───────────────────────────────────────────
# Bot Setup
# ───────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

# ───────────────────────────────────────────
# Helpers
# ───────────────────────────────────────────
def stars(rating: float) -> str:
    """Convert rating to Arabic star display"""
    filled = int(round(rating / 2))
    return "⭐" * filled + "☆" * (5 - filled)

def format_runtime(minutes: int) -> str:
    if not minutes:
        return "غير محدد"
    h = minutes // 60
    m = minutes % 60
    return f"{h}س {m}د" if h else f"{m}د"

def genre_ar(genres: list) -> str:
    return " • ".join([g["name"] for g in genres]) if genres else "غير محدد"

async def tmdb_get(session, endpoint, params=None):
    default_params = {"api_key": TMDB_API_KEY, "language": "ar-SA"}
    if params:
        default_params.update(params)
    async with session.get(f"{TMDB_BASE}{endpoint}", params=default_params) as r:
        return await r.json()

# ───────────────────────────────────────────
# Embeds
# ───────────────────────────────────────────
def movie_embed(data: dict, color=0xE50914) -> discord.Embed:
    title = data.get("title") or data.get("name", "بدون عنوان")
    original = data.get("original_title") or data.get("original_name", "")
    overview = data.get("overview") or "لا يوجد وصف متاح باللغة العربية."
    rating = data.get("vote_average", 0)
    vote_count = data.get("vote_count", 0)
    release = data.get("release_date") or data.get("first_air_date", "")
    year = release[:4] if release else "—"
    poster = f"{TMDB_IMAGE}{data['poster_path']}" if data.get("poster_path") else None
    runtime = data.get("runtime", 0)
    genres = data.get("genres", [])
    tmdb_id = data.get("id")
    media_type = "movie" if data.get("title") else "tv"

    embed = discord.Embed(
        title=f"🎬 {title}",
        description=f"*{original}*\n\n{overview[:400]}{'...' if len(overview) > 400 else ''}",
        color=color,
    )
    if poster:
        embed.set_thumbnail(url=poster)

    embed.add_field(name="⭐ التقييم", value=f"{stars(rating)}\n{rating:.1f}/10 ({vote_count:,} تقييم)", inline=True)
    embed.add_field(name="📅 السنة", value=year, inline=True)

    if runtime:
        embed.add_field(name="⏱️ المدة", value=format_runtime(runtime), inline=True)
    if genres:
        embed.add_field(name="🎭 النوع", value=genre_ar(genres), inline=False)

    embed.add_field(
        name="🔗 TMDB",
        value=f"[اضغط هنا](https://www.themoviedb.org/{media_type}/{tmdb_id})",
        inline=True,
    )
    embed.set_footer(text="🍿 بوت الأفلام | بيانات من TMDB", icon_url="https://www.themoviedb.org/assets/2/favicon-16x16-b362d267873ce9c6a12349a5f5d3c8af26166cad4ecd4b9c6e8e7c8c0b4e2e2.png")
    return embed

def watchparty_embed(movie_title: str, host: discord.Member, channel: discord.VoiceChannel) -> discord.Embed:
    embed = discord.Embed(
        title="🎉 جلسة مشاهدة جماعية!",
        description=f"**{movie_title}**\n\nانضم الكل للڤويس وشاركوا في المشاهدة! 🍿",
        color=0xFFD700,
        timestamp=datetime.utcnow(),
    )
    embed.add_field(name="👤 المضيف", value=host.mention, inline=True)
    embed.add_field(name="🔊 الروم", value=channel.mention, inline=True)
    embed.add_field(
        name="📺 كيف تشارك الشاشة؟",
        value="1️⃣ ادخل الڤويس\n2️⃣ اضغط **شارك شاشتك** من أسفل الشاشة\n3️⃣ اختار النافذة وابدأ البث! 🎬",
        inline=False,
    )
    embed.set_footer(text="استمتعوا بالمشاهدة! 🎥")
    return embed

# ───────────────────────────────────────────
# Slash Commands
# ───────────────────────────────────────────

@tree.command(name="فيلم", description="🎬 ابحث عن فيلم واعرف تفاصيله")
@app_commands.describe(اسم="اسم الفيلم بالعربي أو الإنجليزي")
async def movie_search(interaction: discord.Interaction, اسم: str):
    await interaction.response.defer()
    async with aiohttp.ClientSession() as session:
        data = await tmdb_get(session, "/search/movie", {"query": اسم})
        results = data.get("results", [])

        if not results:
            # Try English fallback
            data = await tmdb_get(session, "/search/movie", {"query": اسم, "language": "en-US"})
            results = data.get("results", [])

        if not results:
            await interaction.followup.send(f"❌ ما لقيت فيلم باسم **{اسم}**. جرب اسم ثاني!")
            return

        movie_id = results[0]["id"]
        movie_data = await tmdb_get(session, f"/movie/{movie_id}")

    embed = movie_embed(movie_data)
    view = WatchPartyView(movie_data.get("title", اسم))
    await interaction.followup.send(embed=embed, view=view)


@tree.command(name="مسلسل", description="📺 ابحث عن مسلسل واعرف تفاصيله")
@app_commands.describe(اسم="اسم المسلسل بالعربي أو الإنجليزي")
async def series_search(interaction: discord.Interaction, اسم: str):
    await interaction.response.defer()
    async with aiohttp.ClientSession() as session:
        data = await tmdb_get(session, "/search/tv", {"query": اسم})
        results = data.get("results", [])

        if not results:
            await interaction.followup.send(f"❌ ما لقيت مسلسل باسم **{اسم}**. جرب اسم ثاني!")
            return

        show_id = results[0]["id"]
        show_data = await tmdb_get(session, f"/tv/{show_id}")

    # Add season/episode info
    seasons = show_data.get("number_of_seasons", "—")
    episodes = show_data.get("number_of_episodes", "—")

    embed = movie_embed(show_data, color=0x1DB954)
    embed.add_field(name="📺 المواسم / الحلقات", value=f"{seasons} مواسم • {episodes} حلقة", inline=True)
    view = WatchPartyView(show_data.get("name", اسم))
    await interaction.followup.send(embed=embed, view=view)


@tree.command(name="جلسة", description="🍿 ابدأ جلسة مشاهدة جماعية في الڤويس")
@app_commands.describe(اسم="اسم الفيلم أو المسلسل")
async def watch_party(interaction: discord.Interaction, اسم: str):
    # Check if user is in voice channel
    if not interaction.user.voice or not interaction.user.voice.channel:
        await interaction.response.send_message(
            "❌ لازم تكون في روم ڤويس أول! ادخل الڤويس وارسل الأمر مرة ثانية.",
            ephemeral=True,
        )
        return

    voice_channel = interaction.user.voice.channel
    await interaction.response.defer()

    # Search for the movie/show
    async with aiohttp.ClientSession() as session:
        movie_data = await tmdb_get(session, "/search/movie", {"query": اسم})
        results = movie_data.get("results", [])
        movie_title = اسم
        movie_embed_data = None

        if results:
            movie_id = results[0]["id"]
            movie_embed_data = await tmdb_get(session, f"/movie/{movie_id}")
            movie_title = movie_embed_data.get("title", اسم)

    embed = watchparty_embed(movie_title, interaction.user, voice_channel)

    if movie_embed_data and movie_embed_data.get("poster_path"):
        embed.set_image(url=f"{TMDB_IMAGE}{movie_embed_data['poster_path']}")

    await interaction.followup.send(
        content=f"@everyone 🎬 يلا الكل على **{voice_channel.name}**!",
        embed=embed,
    )


@tree.command(name="ترند", description="🔥 شوف أكثر الأفلام المشاهدة هالأسبوع")
async def trending(interaction: discord.Interaction):
    await interaction.response.defer()
    async with aiohttp.ClientSession() as session:
        data = await tmdb_get(session, "/trending/movie/week")
        results = data.get("results", [])[:5]

    embed = discord.Embed(
        title="🔥 أكثر الأفلام مشاهدة هالأسبوع",
        color=0xFF6B00,
        timestamp=datetime.utcnow(),
    )

    for i, movie in enumerate(results, 1):
        title = movie.get("title", "بدون عنوان")
        rating = movie.get("vote_average", 0)
        release = movie.get("release_date", "")[:4]
        overview = (movie.get("overview") or "")[:100]
        embed.add_field(
            name=f"{i}. {title} ({release})",
            value=f"{stars(rating)} {rating:.1f}/10\n{overview}{'...' if len(overview) >= 100 else ''}",
            inline=False,
        )

    embed.set_footer(text="🍿 بوت الأفلام | بيانات من TMDB")
    await interaction.followup.send(embed=embed)


@tree.command(name="مساعدة", description="📖 قائمة جميع أوامر البوت")
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🎬 بوت الأفلام — قائمة الأوامر",
        description="البوت الخاص بجلسات المشاهدة الجماعية! 🍿",
        color=0xE50914,
    )
    commands_list = [
        ("🎬 /فيلم [اسم]", "ابحث عن فيلم وشوف تفاصيله بالعربي"),
        ("📺 /مسلسل [اسم]", "ابحث عن مسلسل وشوف تفاصيله"),
        ("🍿 /جلسة [اسم]", "ابدأ جلسة مشاهدة جماعية في الڤويس"),
        ("🔥 /ترند", "شوف أكثر الأفلام مشاهدة هالأسبوع"),
        ("📖 /مساعدة", "تعرف على جميع الأوامر"),
    ]
    for name, value in commands_list:
        embed.add_field(name=name, value=value, inline=False)

    embed.set_footer(text="استمتع بالمشاهدة مع أصحابك! 🎥")
    await interaction.response.send_message(embed=embed)


# ───────────────────────────────────────────
# Watch Party Button View
# ───────────────────────────────────────────
class WatchPartyView(discord.ui.View):
    def __init__(self, movie_title: str):
        super().__init__(timeout=300)
        self.movie_title = movie_title

    @discord.ui.button(label="🍿 ابدأ جلسة مشاهدة!", style=discord.ButtonStyle.danger)
    async def start_party(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.voice or not interaction.user.voice.channel:
            await interaction.response.send_message(
                "❌ لازم تكون في روم ڤويس أول!", ephemeral=True
            )
            return

        voice_channel = interaction.user.voice.channel
        embed = watchparty_embed(self.movie_title, interaction.user, voice_channel)
        await interaction.response.send_message(
            content=f"@everyone 🎬 يلا الكل على **{voice_channel.name}**!",
            embed=embed,
        )


# ───────────────────────────────────────────
# Bot Events
# ───────────────────────────────────────────
@bot.event
async def on_ready():
    await tree.sync()
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="🎬 /فيلم | /مسلسل | /جلسة"
        )
    )
    print(f"✅ البوت شغال: {bot.user}")
    print(f"📡 متصل بـ {len(bot.guilds)} سيرفر")


# ───────────────────────────────────────────
# Run
# ───────────────────────────────────────────
if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("❌ DISCORD_TOKEN مفقود في ملف .env")
        exit(1)
    if not TMDB_API_KEY:
        print("❌ TMDB_API_KEY مفقود في ملف .env")
        exit(1)
    bot.run(DISCORD_TOKEN)
