# Discord Music Bot

A Python-based Discord music bot powered by discord.py, yt-dlp, and supporting libraries.

## Features

- Music playback from YouTube and other sources
- Persistent database storage (SQLite) for queues and playlists
- Role-based permission system
- Playlist management (create, save, load, delete)
- Admin role configuration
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

4. Initialize the database:
```bash
python init_db.py
```

5. Configure the bot:
```bash
cp .env.example .env
# Edit .env with your bot token and other settings
```

6. Run the bot:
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
│   │   ├── playlist.py     # Playlist management
│   │   ├── admin.py        # Admin commands
│   │   └── help.py         # Help commands
│   ├── database/
│   │   ├── __init__.py
│   │   ├── models.py       # Database models
│   │   ├── connection.py    # Database connection
│   │   ├── dao.py         # Data access objects
│   │   ├── permissions.py  # Permission system
│   │   └── init_db.py     # Database initialization
│   └── utils/
│       ├── __init__.py
│       ├── logger.py       # Logging configuration
│       └── error_handler.py # Error handling
├── main.py                 # Bot entry point
├── init_db.py             # Database initialization script
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Commands

### Music Commands
- `!play <url/query>` - Play music from YouTube
- `!skip` - Skip current track
- `!stop` - Stop playback and disconnect
- `!queue` - Show current queue
- `!volume <level>` - Adjust volume (0-100)
- `!pause` - Pause current song
- `!resume` - Resume paused song

### Playlist Commands
- `!playlist` - List available playlists
- `!playlist create <name> [description]` - Create a new playlist (admin)
- `!playlist delete <id>` - Delete a playlist (admin)
- `!playlist add <id> <song>` - Add song to playlist (admin)
- `!playlist load <id>` - Load playlist into queue
- `!playlist show <id>` - Show playlist contents

### Admin Commands
- `!admin` - Show admin commands
- `!admin role add <role>` - Add admin role (admin)
- `!admin role remove <role>` - Remove admin role (admin)
- `!admin role list` - List admin roles (admin)
- `!checkadmin [user]` - Check admin status
- `!restart` - Restart bot (server admin only)
- `!shutdown` - Shutdown bot (server admin only)

## Persistence & Permissions

### Database Storage
The bot uses SQLite for persistent storage:
- **Queues**: Music queues are saved and restored after bot restarts
- **Playlists**: Saved playlists persist across sessions
- **Configuration**: Guild settings and admin roles are stored

### Role-Based Permissions
The bot implements a tiered permission system:
- **Everyone**: Basic music commands (play, skip, queue, etc.)
- **Bot Admin**: Playlist management, role configuration (requires admin role)
- **Server Admin**: Bot restart/shutdown (requires Discord Administrator permission)

#### Setting up Admin Roles
1. Use `!admin role add <role>` to grant bot admin privileges to a Discord role
2. Users with that role can use admin commands like playlist management
3. Server administrators always have full privileges regardless of role configuration

#### Data Persistence
- All music queues are automatically saved to the database
- After a restart, queued songs are preserved
- Currently playing song is cleared on restart (but queued songs remain)
- Volume settings and guild configuration persist

## License

MIT License