module.exports = {
  // Bot configuration
  token: process.env.DISCORD_BOT_TOKEN || 'YOUR_BOT_TOKEN_HERE',
  prefix: process.env.BOT_PREFIX || '!',
  
  // Voting system configuration
  voting: {
    // Percentage of members in voice channel required to pass a vote (0-100)
    threshold: parseInt(process.env.VOTING_THRESHOLD) || 50,
    // Time in milliseconds before a vote expires
    timeout: parseInt(process.env.VOTING_TIMEOUT) || 30000, // 30 seconds
    // Minimum number of votes required regardless of percentage
    minimumVotes: parseInt(process.env.MINIMUM_VOTES) || 2
  },
  
  // Audio effects configuration
  audioEffects: {
    // Default intensity for effects that support it (0-100)
    defaultIntensity: parseInt(process.env.DEFAULT_EFFECT_INTENSITY) || 50,
    // Maximum allowed intensity
    maxIntensity: parseInt(process.env.MAX_EFFECT_INTENSITY) || 100
  },
  
  // Music player configuration
  player: {
    // Leave voice channel when empty (true/false)
    leaveOnEmpty: process.env.LEAVE_ON_EMPTY !== 'false',
    // Leave voice channel when queue finishes (true/false)
    leaveOnFinish: process.env.LEAVE_ON_FINISH !== 'false',
    // Maximum queue size
    maxQueueSize: parseInt(process.env.MAX_QUEUE_SIZE) || 50,
    // Volume (0-100)
    defaultVolume: parseInt(process.env.DEFAULT_VOLUME) || 75
  }
};