# Discord Music Bot with Voting System

A Discord music bot featuring a voting system for skip/pause actions and comprehensive audio effects with presets and validation.

## Features

### 🗳️ Voting System
- **Skip Voting**: Guild members can vote to skip the current song
- **Pause Voting**: Guild members can vote to pause the current song
- **Configurable Thresholds**: Set the percentage of voice channel members required to pass a vote
- **Real-time Status**: Check current vote status and see who has voted
- **Auto-expiration**: Votes automatically expire if they don't reach the required threshold

### 🎵 Audio Effects
- **10+ Effects**: Bass boost, nightcore, vaporwave, treble boost, surround, echo, reverse, karaoke, 8-bit, and radio
- **Intensity Control**: Many effects support adjustable intensity levels (1-100)
- **Presets**: Each effect has carefully tuned presets for optimal sound
- **Validation**: Validates effect names and parameters with helpful error messages
- **Help System**: Comprehensive help showing all available effects and usage

### 📊 Feedback Embeds
- **Vote Status**: Real-time updates showing vote progress and time remaining
- **Effect Notifications**: Clear feedback when effects are applied
- **Error Messages**: Detailed error messages with suggestions for fixing issues
- **Rich Embeds**: Beautiful, informative embeds for all bot interactions

## Commands

### Music Commands
- `!play <song>` - Play a song or add it to the queue
- `!skip` - Start a vote to skip the current song
- `!pause` - Start a vote to pause the current song
- `!resume` - Resume paused music (no vote required)

### Effects Commands
- `!effect <name> [intensity]` - Apply an audio effect
- `!effects` - Show all available effects with descriptions and usage

### Voting Commands
- `!vote` - Check the status of any active votes
- `!help` - Show all available commands

## Setup

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Configure Bot Token**
   - Copy `.env.example` to `.env`
   - Replace `YOUR_BOT_TOKEN_HERE` with your Discord bot token

3. **Create Discord Bot Application**
   - Go to the [Discord Developer Portal](https://discord.com/developers/applications)
   - Create a new application
   - Add a bot user
   - Enable the following intents:
     - Server Members Intent
     - Message Content Intent
     - Voice States Intent

4. **Invite Bot to Server**
   - Generate an OAuth2 URL with the following scopes:
     - `bot`
     - `applications.commands`
   - Required permissions:
     - Connect
     - Speak
     - Send Messages
     - Embed Links
     - Read Message History
     - Use External Emojis
     - Add Reactions

5. **Run the Bot**
   ```bash
   npm start
   ```
   For development:
   ```bash
   npm run dev
   ```

## Configuration

The bot can be configured through environment variables or by modifying `src/config.js`:

```javascript
module.exports = {
  token: process.env.DISCORD_BOT_TOKEN,
  prefix: '!',
  voting: {
    threshold: 50,        // Percentage of voice channel members required
    timeout: 30000,       // Vote timeout in milliseconds (30 seconds)
    minimumVotes: 2       // Minimum votes required regardless of percentage
  },
  audioEffects: {
    defaultIntensity: 50, // Default intensity for effects that support it
    maxIntensity: 100     // Maximum allowed intensity
  }
};
```

## Available Effects

| Effect | Description | Intensity |
|--------|-------------|-----------|
| **bassboost** | Enhances low frequencies for deeper bass | 1-100 |
| **nightcore** | Increases pitch and speed for high-energy effect | No |
| **vaporwave** | Slows down and lowers pitch for nostalgic effect | No |
| **trebleboost** | Enhances high frequencies for clearer audio | 1-100 |
| **surround** | Creates virtual surround sound effect | 1-100 |
| **echo** | Adds echo effect to the audio | 1-100 |
| **reverse** | Plays audio in reverse | No |
| **karaoke** | Reduces vocals for karaoke-style playback | 1-100 |
| **8bit** | Converts audio to retro 8-bit style | No |
| **radio** | Simulates AM/FM radio quality | No |

## Examples

### Voting Examples
```
!skip              # Start a vote to skip current song
!vote              # Check current vote status
```

### Effects Examples
```
!effect bassboost              # Apply bassboost with default intensity (50%)
!effect bassboost 75           # Apply bassboost with 75% intensity
!effect nightcore              # Apply nightcore effect
!effects                       # Show all available effects
```

## How Voting Works

1. **Starting a Vote**: Any guild member in a voice channel can start a vote with `!skip` or `!pause`
2. **Vote Calculation**: The required votes are calculated as the higher of:
   - 50% of members in the voice channel (configurable)
   - The minimum vote threshold (default: 2 votes)
3. **Vote Collection**: Members in the same voice channel can vote
4. **Execution**: If the threshold is met, the action is executed automatically
5. **Expiration**: Votes expire after 30 seconds if the threshold isn't met

## Error Handling

The bot includes comprehensive error handling:
- Invalid effect names with suggestions
- Out-of-range intensity values with valid ranges
- Missing voice channel requirements
- No music playing scenarios
- Vote conflict handling (prevents multiple simultaneous votes)

## Dependencies

- **discord.js**: Discord API wrapper
- **@discordjs/voice**: Discord voice support
- **distube**: Music streaming and queue management
- **@distube/ytdl-core**: YouTube audio extraction
- **ffmpeg-static**: FFmpeg binary for audio processing

## License

MIT License