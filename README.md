# Discord Music Bot

A Python-based Discord music bot powered by discord.py, yt-dlp, and supporting libraries.

## Features

- Music playback from YouTube and other sources
- Command handling with discord.py
- Structured logging and error handling
- Environment-based configuration
- Extensible cog-based architecture

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- A Discord bot token (create at https://discord.com/developers/applications)
- FFmpeg installed on your system

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd discord-music-bot
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure the bot:
```bash
cp .env.example .env
# Edit .env with your bot token and other settings
```

5. Run the bot:
```bash
python main.py
```

### Configuration

Edit the `.env` file with your settings:

```
DISCORD_BOT_TOKEN=your_bot_token_here
COMMAND_PREFIX=!
LOG_LEVEL=INFO
```

## Project Structure

```
discord-music-bot/
├── src/
│   ├── bot/
│   │   ├── __init__.py
│   │   ├── bot.py          # Main bot class
│   │   └── events.py       # Event handlers
│   ├── cogs/
│   │   ├── __init__.py
│   │   ├── music.py        # Music commands
│   │   └── help.py         # Help commands
│   └── utils/
│       ├── __init__.py
│       ├── logger.py       # Logging configuration
│       └── error_handler.py # Error handling
├── main.py                 # Bot entry point
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Commands

- `!help` - Show available commands
- `!play <url/query>` - Play music from YouTube
- `!skip` - Skip current track
- `!stop` - Stop playback and disconnect
- `!queue` - Show current queue
- `!volume <level>` - Adjust volume (0-100)

## License

MIT License