#!/usr/bin/env node

require('dotenv').config();
const { Client, GatewayIntentBits } = require('discord.js');

// Import configuration
const config = require('./src/config');

// Validate token
if (!config.token || config.token === 'YOUR_BOT_TOKEN_HERE') {
  console.error('❌ ERROR: No Discord bot token provided!');
  console.error('Please set DISCORD_BOT_TOKEN environment variable or update src/config.js');
  console.error('You can get a token from: https://discord.com/developers/applications');
  process.exit(1);
}

// Create and start the bot
console.log('🚀 Starting Discord Music Bot...');
console.log(`📋 Prefix: ${config.prefix}`);
console.log(`🗳️ Voting threshold: ${config.voting.threshold}% (${config.voting.minimumVotes} minimum)`);
console.log(`⏱️ Vote timeout: ${config.voting.timeout / 1000}s`);

// Import and run the main bot
require('./src/index.js');