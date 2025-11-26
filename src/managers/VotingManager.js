const { EmbedBuilder } = require('discord.js');
const config = require('../config');

class VotingManager {
  constructor() {
    this.activeVotes = new Map(); // guildId -> vote data
    this.voteMessages = new Map(); // guildId -> messageId
  }

  initiateVote(guildId, voteType, initiator, actionData) {
    // Check if there's already an active vote of this type
    const existingVote = this.activeVotes.get(guildId);
    if (existingVote && existingVote.type === voteType) {
      return { started: false, reason: 'Already active' };
    }

    // Calculate required votes based on voice channel members
    const voiceChannel = initiator.voice.channel;
    const voiceMembers = voiceChannel.members.filter(member => !member.user.bot);
    const totalMembers = voiceMembers.size;
    
    const requiredVotes = Math.max(
      Math.ceil(totalMembers * (config.voting.threshold / 100)),
      config.voting.minimumVotes
    );

    // Create vote object
    const vote = {
      id: `${guildId}-${voteType}-${Date.now()}`,
      guildId,
      type: voteType, // 'skip' or 'pause'
      initiator,
      voters: new Set([initiator.id]),
      votes: 1,
      required: requiredVotes,
      totalMembers,
      action: actionData.action,
      queue: actionData.queue,
      createdAt: Date.now(),
      expires: Date.now() + config.voting.timeout
    };

    this.activeVotes.set(guildId, vote);

    // Set timeout for vote expiration
    setTimeout(() => {
      this.expireVote(guildId);
    }, config.voting.timeout);

    // Listen for reactions or additional votes
    this.setupVoteListeners(guildId, vote);

    return { 
      started: true, 
      votes: vote.votes, 
      required: vote.required,
      totalMembers: vote.totalMembers
    };
  }

  setVoteMessage(guildId, messageId) {
    this.voteMessages.set(guildId, messageId);
  }

  setupVoteListeners(guildId, vote) {
    // In a real implementation, you might use message reactions
    // For this example, we'll simulate additional votes coming in
    // This would typically be handled through message reactions or separate commands
  }

  addVote(guildId, member) {
    const vote = this.activeVotes.get(guildId);
    if (!vote) {
      return { success: false, reason: 'No active vote' };
    }

    if (vote.voters.has(member.id)) {
      return { success: false, reason: 'Already voted' };
    }

    if (member.voice.channelId !== vote.initiator.voice.channelId) {
      return { success: false, reason: 'Not in same voice channel' };
    }

    vote.voters.add(member.id);
    vote.votes++;

    // Check if vote has passed
    if (vote.votes >= vote.required) {
      return this.executeVote(guildId);
    }

    return { 
      success: true, 
      votes: vote.votes, 
      required: vote.required,
      percentage: Math.round((vote.votes / vote.required) * 100)
    };
  }

  executeVote(guildId) {
    const vote = this.activeVotes.get(guildId);
    if (!vote) {
      return { success: false, reason: 'No active vote' };
    }

    try {
      // Execute the action
      vote.action();

      // Create success embed
      const embed = new EmbedBuilder()
        .setColor('#00FF00')
        .setTitle(`Vote Passed: ${vote.type.charAt(0).toUpperCase() + vote.type.slice(1)}`)
        .setDescription(`The vote to ${vote.type} has passed with ${vote.votes}/${vote.required} votes!`)
        .addFields(
          { name: 'Action Executed', value: vote.type.charAt(0).toUpperCase() + vote.type.slice(1), inline: true },
          { name: 'Voters', value: vote.voters.size > 0 ? `${vote.voters.size} members` : 'Unknown', inline: true }
        )
        .setTimestamp();

      // Send notification to the text channel where the vote was initiated
      if (vote.queue && vote.queue.textChannel) {
        vote.queue.textChannel.send({ embeds: [embed] });
      }

      // Clean up the vote and message tracking
      this.activeVotes.delete(guildId);
      this.voteMessages.delete(guildId);

      return { success: true, executed: true };
    } catch (error) {
      console.error('Vote execution error:', error);
      
      // Create error embed
      const embed = new EmbedBuilder()
        .setColor('#FF0000')
        .setTitle(`Vote Failed: ${vote.type.charAt(0).toUpperCase() + vote.type.slice(1)}`)
        .setDescription(`The vote to ${vote.type} passed but the action failed to execute.`)
        .setTimestamp();

      if (vote.queue && vote.queue.textChannel) {
        vote.queue.textChannel.send({ embeds: [embed] });
      }

      this.activeVotes.delete(guildId);
      this.voteMessages.delete(guildId);
      return { success: false, reason: 'Execution failed' };
    }
  }

  expireVote(guildId) {
    const vote = this.activeVotes.get(guildId);
    if (!vote) {
      return;
    }

    // Create expiration embed
    const embed = new EmbedBuilder()
      .setColor('#FF9900')
      .setTitle(`Vote Expired: ${vote.type.charAt(0).toUpperCase() + vote.type.slice(1)}`)
      .setDescription(`The vote to ${vote.type} has expired due to insufficient votes.`)
      .addFields(
        { name: 'Final Count', value: `${vote.votes}/${vote.required} (${Math.round((vote.votes / vote.required) * 100)}%)`, inline: true },
        { name: 'Required', value: `${vote.required} votes (${config.voting.threshold}% of ${vote.totalMembers} members)`, inline: true }
      )
      .setTimestamp();

    // Send notification to the text channel
    if (vote.queue && vote.queue.textChannel) {
      vote.queue.textChannel.send({ embeds: [embed] });
    }

    // Clean up the vote and message tracking
    this.activeVotes.delete(guildId);
    this.voteMessages.delete(guildId);
  }

  getVoteStatus(guildId) {
    const vote = this.activeVotes.get(guildId);
    if (!vote) {
      return null;
    }

    return {
      id: vote.id,
      type: vote.type,
      initiator: vote.initiator,
      votes: vote.votes,
      required: vote.required,
      totalMembers: vote.totalMembers,
      percentage: Math.round((vote.votes / vote.required) * 100),
      expires: vote.expires,
      voters: Array.from(vote.voters).map(voterId => {
        // In a real implementation, you'd fetch the member object
        // For now, return the ID which will be converted to display name in the main file
        return { id: voterId, displayName: `<@${voterId}>` };
      })
    };
  }

  // Method to handle voting through message reactions (optional enhancement)
  async handleReactionAdd(reaction, user) {
    if (user.bot) return;

    const message = reaction.message;
    const guildId = message.guild.id;
    
    // Check if this reaction is on a vote message
    const trackedMessageId = this.voteMessages.get(guildId);
    if (!trackedMessageId || message.id !== trackedMessageId) {
      return;
    }

    const vote = this.activeVotes.get(guildId);
    if (!vote) {
      return;
    }

    // Check if the reaction emoji matches the vote type
    const validEmoji = vote.type === 'skip' ? '👍' : '⏸️';
    if (reaction.emoji.name !== validEmoji) {
      return;
    }

    // Get the member and add their vote
    const member = await message.guild.members.fetch(user.id);
    const result = this.addVote(guildId, member);

    if (result.success) {
      // Update the embed with new vote count
      try {
        const embed = message.embeds[0];
        const updatedEmbed = EmbedBuilder.from(embed)
          .spliceFields(0, 1, {
            name: 'Current Votes',
            value: `${result.votes}/${result.required} (${result.percentage}%)`,
            inline: true
          });

        await message.edit({ embeds: [updatedEmbed] });
      } catch (error) {
        console.error('Error updating vote embed:', error);
      }
    }
  }

  // Method to manually add votes (for testing or alternative voting methods)
  manualVote(guildId, member) {
    return this.addVote(guildId, member);
  }
}

module.exports = VotingManager;