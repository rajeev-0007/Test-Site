const { Client, GatewayIntentBits, EmbedBuilder } = require('discord.js');
const { DisTube } = require('distube');
const { joinVoiceChannel, createAudioPlayer, createAudioResource } = require('@discordjs/voice');
const VotingManager = require('./managers/VotingManager');
const AudioEffectsManager = require('./managers/AudioEffectsManager');
const config = require('./config');

const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.GuildVoiceStates,
    GatewayIntentBits.MessageContent
  ]
});

const votingManager = new VotingManager();
const audioEffectsManager = new AudioEffectsManager();

const distube = new DisTube(client, {
  leaveOnEmpty: false,
  leaveOnFinish: false,
  emitNewSongOnly: true
});

client.once('ready', () => {
  console.log(`Logged in as ${client.user.tag}!`);
});

client.on('messageCreate', async (message) => {
  if (message.author.bot || !message.guild) return;

  const args = message.content.slice(config.prefix.length).trim().split(/ +/);
  const command = args.shift().toLowerCase();

  try {
    switch (command) {
      case 'play':
        await handlePlay(message, args);
        break;
      case 'skip':
        await handleSkip(message);
        break;
      case 'pause':
        await handlePause(message);
        break;
      case 'resume':
        await handleResume(message);
        break;
      case 'effect':
        await handleEffect(message, args);
        break;
      case 'effects':
        await handleEffectsHelp(message);
        break;
      case 'vote':
        await handleVoteStatus(message);
        break;
      case 'help':
        await handleHelp(message);
        break;
    }
  } catch (error) {
    console.error('Command error:', error);
    const errorEmbed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Error')
      .setDescription('An error occurred while executing this command.')
      .setTimestamp();
    await message.reply({ embeds: [errorEmbed] });
  }
});

// Handle reaction-based voting
client.on('messageReactionAdd', async (reaction, user) => {
  if (user.bot) return;
  
  await votingManager.handleReactionAdd(reaction, user);
});

async function handlePlay(message, args) {
  if (!args[0]) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('Usage Error')
      .setDescription('Please provide a song name or URL.')
      .addFields({ name: 'Example', value: `${config.prefix}play never gonna give you up` })
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const voiceChannel = message.member.voice.channel;
  if (!voiceChannel) {
    const embed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Voice Channel Required')
      .setDescription('You must be in a voice channel to play music!')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  try {
    await distube.play(voiceChannel, args.join(' '), {
      member: message.member,
      textChannel: message.channel,
      message
    });
  } catch (error) {
    const embed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Playback Error')
      .setDescription('Could not play the requested song.')
      .setTimestamp();
    await message.reply({ embeds: [embed] });
  }
}

async function handleSkip(message) {
  const voiceChannel = message.member.voice.channel;
  if (!voiceChannel) {
    const embed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Voice Channel Required')
      .setDescription('You must be in a voice channel to vote to skip!')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const queue = distube.getQueue(message.guild.id);
  if (!queue) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('No Music Playing')
      .setDescription('There is no music currently playing to skip.')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const result = await votingManager.initiateVote(message.guild.id, 'skip', message.member, {
    queue,
    action: () => distube.skip(message.guild.id)
  });

  if (result.started) {
    const embed = new EmbedBuilder()
      .setColor('#00FF00')
      .setTitle('Skip Vote Started')
      .setDescription(`A vote to skip the current song has been started by ${message.member.displayName}!`)
      .addFields(
        { name: 'Current Votes', value: `${result.votes}/${result.required} (${Math.round(result.votes/result.required * 100)}%)`, inline: true },
        { name: 'Time Remaining', value: `${config.voting.timeout / 1000}s`, inline: true }
      )
      .setFooter({ text: 'React with 👍 to vote for skipping' })
      .setTimestamp();
    
    const voteMessage = await message.channel.send({ embeds: [embed] });
    await voteMessage.react('👍');
    
    // Store the message ID for vote tracking
    votingManager.setVoteMessage(message.guild.id, voteMessage.id);
  } else {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('Vote Already Active')
      .setDescription('A skip vote is already in progress. Use !vote to check the status.')
      .setTimestamp();
    await message.reply({ embeds: [embed] });
  }
}

async function handlePause(message) {
  const voiceChannel = message.member.voice.channel;
  if (!voiceChannel) {
    const embed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Voice Channel Required')
      .setDescription('You must be in a voice channel to vote to pause!')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const queue = distube.getQueue(message.guild.id);
  if (!queue) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('No Music Playing')
      .setDescription('There is no music currently playing to pause.')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  if (queue.paused) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('Already Paused')
      .setDescription('The music is already paused!')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const result = await votingManager.initiateVote(message.guild.id, 'pause', message.member, {
    queue,
    action: () => distube.pause(message.guild.id)
  });

  if (result.started) {
    const embed = new EmbedBuilder()
      .setColor('#00FF00')
      .setTitle('Pause Vote Started')
      .setDescription(`A vote to pause the current song has been started by ${message.member.displayName}!`)
      .addFields(
        { name: 'Current Votes', value: `${result.votes}/${result.required} (${Math.round(result.votes/result.required * 100)}%)`, inline: true },
        { name: 'Time Remaining', value: `${config.voting.timeout / 1000}s`, inline: true }
      )
      .setFooter({ text: 'React with ⏸️ to vote for pausing' })
      .setTimestamp();
    
    const voteMessage = await message.channel.send({ embeds: [embed] });
    await voteMessage.react('⏸️');
    
    // Store the message ID for vote tracking
    votingManager.setVoteMessage(message.guild.id, voteMessage.id);
  } else {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('Vote Already Active')
      .setDescription('A pause vote is already in progress. Use !vote to check the status.')
      .setTimestamp();
    await message.reply({ embeds: [embed] });
  }
}

async function handleResume(message) {
  const queue = distube.getQueue(message.guild.id);
  if (!queue) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('No Music Playing')
      .setDescription('There is no music currently playing.')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  if (!queue.paused) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('Already Playing')
      .setDescription('The music is already playing!')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  try {
    await distube.resume(message.guild.id);
    const embed = new EmbedBuilder()
      .setColor('#00FF00')
      .setTitle('Resumed')
      .setDescription('Music has been resumed!')
      .setTimestamp();
    await message.reply({ embeds: [embed] });
  } catch (error) {
    const embed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Resume Error')
      .setDescription('Could not resume the music.')
      .setTimestamp();
    await message.reply({ embeds: [embed] });
  }
}

async function handleEffect(message, args) {
  if (!args[0]) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('Usage Error')
      .setDescription('Please provide an effect name or use !effects to see available options.')
      .addFields({ name: 'Example', value: `${config.prefix}effect bassboost` })
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const voiceChannel = message.member.voice.channel;
  if (!voiceChannel) {
    const embed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Voice Channel Required')
      .setDescription('You must be in a voice channel to apply effects!')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const queue = distube.getQueue(message.guild.id);
  if (!queue) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('No Music Playing')
      .setDescription('There is no music currently playing to apply effects to.')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const effectName = args[0].toLowerCase();
  const intensity = args[1] ? parseInt(args[1]) : null;

  try {
    const result = await audioEffectsManager.applyEffect(effectName, intensity);
    
    if (result.success) {
      const embed = new EmbedBuilder()
        .setColor('#00FF00')
        .setTitle('Effect Applied')
        .setDescription(`Successfully applied ${result.displayName} effect!`)
        .addFields(
          { name: 'Effect', value: result.displayName, inline: true },
          { name: 'Intensity', value: result.intensity ? `${result.intensity}%` : 'Default', inline: true }
        )
        .setTimestamp();
      await message.reply({ embeds: [embed] });
    } else {
      const embed = new EmbedBuilder()
        .setColor('#FF0000')
        .setTitle('Invalid Effect')
        .setDescription(result.error)
        .addFields({ name: 'Available Effects', value: audioEffectsManager.getAvailableEffects().map(e => `\`${e.name}\``).join(', ') })
        .setTimestamp();
      await message.reply({ embeds: [embed] });
    }
  } catch (error) {
    const embed = new EmbedBuilder()
      .setColor('#FF0000')
      .setTitle('Effect Error')
      .setDescription('An error occurred while applying the effect.')
      .setTimestamp();
    await message.reply({ embeds: [embed] });
  }
}

async function handleEffectsHelp(message) {
  const effects = audioEffectsManager.getAvailableEffects();
  
  const embed = new EmbedBuilder()
    .setColor('#0099FF')
    .setTitle('Available Audio Effects')
    .setDescription('Here are the available audio effects you can use:')
    .setTimestamp();

  effects.forEach(effect => {
    embed.addFields({
      name: `${effect.name} - ${effect.displayName}`,
      value: `${effect.description}\n**Usage:** \`${config.prefix}effect ${effect.name}${effect.hasIntensity ? ' [intensity]' : ''}\`\n**Preset:** \`${effect.preset}\``,
      inline: false
    });
  });

  embed.addFields({
    name: 'Examples',
    value: `\`${config.prefix}effect bassboost\` - Apply bassboost with default intensity\n\`${config.prefix}effect bassboost 75\` - Apply bassboost with 75% intensity`
  });

  await message.reply({ embeds: [embed] });
}

async function handleVoteStatus(message) {
  const status = votingManager.getVoteStatus(message.guild.id);
  
  if (!status) {
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle('No Active Votes')
      .setDescription('There are no active votes in this server.')
      .setTimestamp();
    return message.reply({ embeds: [embed] });
  }

  const embed = new EmbedBuilder()
    .setColor('#0099FF')
    .setTitle(`Active ${status.type} Vote`)
    .setDescription(`Vote started by ${status.initiator.displayName}`)
    .addFields(
      { name: 'Current Votes', value: `${status.votes}/${status.required} (${Math.round(status.votes/status.required * 100)}%)`, inline: true },
      { name: 'Time Remaining', value: `${Math.max(0, Math.ceil((status.expires - Date.now()) / 1000))}s`, inline: true },
      { name: 'Voters', value: status.voters.map(v => v.displayName).join(', ') || 'None yet' }
    )
    .setTimestamp();
  
  await message.reply({ embeds: [embed] });
}

async function handleHelp(message) {
  const embed = new EmbedBuilder()
    .setColor('#0099FF')
    .setTitle('Bot Commands')
    .setDescription('Here are all the available commands:')
    .addFields(
      { name: 'Music Commands', value: `\`${config.prefix}play <song>\` - Play a song\n\`${config.prefix}skip\` - Vote to skip current song\n\`${config.prefix}pause\` - Vote to pause current song\n\`${config.prefix}resume\` - Resume paused music` },
      { name: 'Effects Commands', value: `\`${config.prefix}effect <name> [intensity]\` - Apply audio effect\n\`${config.prefix}effects\` - Show available effects` },
      { name: 'Voting Commands', value: `\`${config.prefix}vote\` - Check current vote status` }
    )
    .setFooter({ text: 'Skip and pause actions require voting from guild members' })
    .setTimestamp();
  
  await message.reply({ embeds: [embed] });
}

distube.on('playSong', (queue, song) => {
  const embed = new EmbedBuilder()
    .setColor('#00FF00')
    .setTitle('Now Playing')
    .setDescription(`🎵 ${song.name}`)
    .addFields(
      { name: 'Duration', value: song.formattedDuration, inline: true },
      { name: 'Requested by', value: song.user.displayName, inline: true }
    )
    .setThumbnail(song.thumbnail)
    .setTimestamp();
  queue.textChannel.send({ embeds: [embed] });
});

distube.on('addSong', (queue, song) => {
  const embed = new EmbedBuilder()
    .setColor('#0099FF')
    .setTitle('Added to Queue')
    .setDescription(`🎵 ${song.name}`)
    .addFields(
      { name: 'Duration', value: song.formattedDuration, inline: true },
      { name: 'Position in Queue', value: `${queue.songs.length}`, inline: true }
    )
    .setTimestamp();
  queue.textChannel.send({ embeds: [embed] });
});

distube.on('error', (channel, error) => {
  console.error('DisTube error:', error);
  const embed = new EmbedBuilder()
    .setColor('#FF0000')
    .setTitle('Playback Error')
    .setDescription('An error occurred during playback.')
    .setTimestamp();
  channel.send({ embeds: [embed] });
});

client.login(config.token);