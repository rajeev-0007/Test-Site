# Discord Music Bot

A comprehensive Discord music bot supporting YouTube, Spotify, and SoundCloud with advanced queue management and audio effects.

## Features

### 🎵 Music Sources
- **YouTube** - Direct URLs and search queries
- **Spotify** - Track URLs and URIs (automatically resolved to YouTube)
- **SoundCloud** - Track and playlist URLs

### 📋 Queue Management
- Enqueue/dequeue tracks
- View current queue with detailed information
- Shuffle and repeat modes (off, track, queue)
- Clear queue functionality
- Move tracks within queue
- Import/export playlists as JSON

### 🎛️ Audio Effects
- Volume control (0-150%)
- Bass boost (-20 to +20 dB)
- Treble adjustment (-20 to +20 dB)
- Playback speed control (0.5x to 2.0x)
- Pitch adjustment (0.5x to 2.0x)
- Reset all effects to default

### 🔊 Voice Channel Management
- Join/leave voice channels
- Play/pause/stop/resume controls
- Multi-guild support (isolated sessions)
- Automatic cleanup when bot leaves guilds

## Setup

### Prerequisites
- Python 3.8 or higher
- FFmpeg installed on your system
- Discord bot application with proper intents

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd music-bot
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg:**
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt update && sudo apt install ffmpeg
   ```
   
   **macOS:**
   ```bash
   brew install ffmpeg
   ```
   
   **Windows:**
   Download from [FFmpeg official website](https://ffmpeg.org/download.html) and add to PATH

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and fill in your credentials:
   ```env
   DISCORD_TOKEN=your_discord_bot_token_here
   SPOTIFY_CLIENT_ID=your_spotify_client_id_here
   SPOTIFY_CLIENT_SECRET=your_spotify_client_secret_here
   ```

### Discord Bot Setup

1. **Create a Discord Application:**
   - Go to [Discord Developer Portal](https://discord.com/developers/applications)
   - Click "New Application" and give it a name
   - Go to the "Bot" section and click "Add Bot"

2. **Configure Bot Permissions:**
   - Enable **Message Content Intent**
   - Enable **Server Members Intent** 
   - Enable **Voice State Intent**

3. **Generate Bot Token:**
   - Click "Reset Token" to generate your bot token
   - Copy this token to your `.env` file

4. **Invite Bot to Server:**
   - Go to "OAuth2" → "URL Generator"
   - Select scopes: `bot` and `applications.commands`
   - Select permissions:
     - Connect
     - Speak
     - Read Messages
     - Send Messages
     - Embed Links
     - Use External Emojis
     - Read Message History
     - Add Reactions
   - Copy the generated URL and invite the bot to your server

### Spotify Setup (Optional)

1. **Create Spotify Application:**
   - Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
   - Click "Create an App"
   - Fill in app details and create

2. **Get Credentials:**
   - Go to your app dashboard
   - Copy "Client ID" and generate a "Client Secret"
   - Add these to your `.env` file

## Usage

### Basic Commands
```bash
!play never gonna give you up          # Play a YouTube search
!play https://youtube.com/watch?v=...  # Play YouTube URL
!play https://open.spotify.com/track/... # Play Spotify track
!queue                                 # Show current queue
!skip                                  # Skip current track
!pause                                 # Pause playback
!resume                                # Resume playback
!stop                                  # Stop and clear queue
```

### Queue Management
```bash
!remove 3                              # Remove track at position 3
!clear                                 # Clear entire queue
!shuffle                               # Toggle shuffle mode
!repeat queue                          # Set repeat mode to queue
!export                                # Export queue as JSON
!import                                # Import playlist from file
```

### Audio Effects
```bash
!volume 75                             # Set volume to 75%
!bassboost 10                          # Set bass boost to +10
!effects                               # Show current effects
!effects treble 5                      # Set treble to +5
!effects speed 1.5                     # Set playback speed to 1.5x
!effects reset                         # Reset all effects
```

### Voice Control
```bash
!join                                  # Join your voice channel
!leave                                 # Leave voice channel
```

## Configuration

You can modify the bot's behavior by editing `config.py`:

- Audio quality settings
- Default volume levels
- FFmpeg options
- yt-dlp format options

## Troubleshooting

### Common Issues

1. **Bot doesn't join voice channel:**
   - Check that the bot has proper permissions
   - Ensure you're in a voice channel when using commands
   - Verify FFmpeg is installed correctly

2. **Spotify links don't work:**
   - Make sure Spotify credentials are correct in `.env`
   - Check that your Spotify app is properly configured

3. **Audio quality issues:**
   - Check your internet connection
   - Try adjusting FFmpeg options in `config.py`
   - Ensure sufficient system resources

4. **Bot goes offline:**
   - Check the bot token in `.env`
   - Monitor console for error messages
   - Ensure the bot has proper intents enabled

### Getting Help

- Use `!help` to see all available commands
- Use `!help [command]` for specific command help
- Check console output for error messages

## Development

### Project Structure
```
music-bot/
├── main.py              # Bot entry point
├── config.py            # Configuration settings
├── requirements.txt     # Python dependencies
├── cogs/
│   ├── __init__.py
│   └── music.py         # Music commands and functionality
└── utils/
    ├── __init__.py
    ├── audio_player.py      # Audio streaming and effects
    ├── queue_manager.py     # Queue and playlist management
    └── music_source_resolver.py  # Music source resolution
```

### Adding New Features

1. **New Commands:** Add to `cogs/music.py`
2. **Audio Effects:** Modify `utils/audio_player.py`
3. **Music Sources:** Extend `utils/music_source_resolver.py`
4. **Queue Features:** Enhance `utils/queue_manager.py`

## License

This project is open source. Feel free to contribute or fork for your own use!