const Discord = require('discord.js');
const VotingManager = require('./src/managers/VotingManager');
const AudioEffectsManager = require('./src/managers/AudioEffectsManager');

// Mock Discord objects for testing
const mockMember = {
  id: '123456789',
  displayName: 'TestUser',
  voice: {
    channel: {
      members: {
        filter: () => ({
          size: 4 // 4 members in voice channel
        })
      }
    }
  },
  guild: {
    members: {
      fetch: () => Promise.resolve(mockMember)
    }
  }
};

const mockQueue = {
  textChannel: {
    send: (data) => {
      console.log('Mock message sent:', data.embeds[0].title);
      return Promise.resolve({ id: 'mock-message-id', react: () => Promise.resolve() });
    }
  }
};

// Test VotingManager
async function testVoting() {
  console.log('=== Testing VotingManager ===');
  
  const votingManager = new VotingManager();
  
  // Test skip vote initiation
  console.log('\n1. Testing skip vote initiation...');
  const result = votingManager.initiateVote('test-guild', 'skip', mockMember, {
    queue: mockQueue,
    action: () => console.log('Skip action executed!')
  });
  
  console.log('Vote initiation result:', result);
  
  // Test adding votes
  console.log('\n2. Testing vote addition...');
  const voteResult = votingManager.addVote('test-guild', { ...mockMember, id: '987654321' });
  console.log('Vote addition result:', voteResult);
  
  // Test vote status
  console.log('\n3. Testing vote status...');
  const status = votingManager.getVoteStatus('test-guild');
  console.log('Vote status:', status);
  
  // Test effects (non-Discord parts)
  console.log('\n=== Testing AudioEffectsManager ===');
  
  const effectsManager = new AudioEffectsManager();
  
  // Test valid effect
  console.log('\n4. Testing valid effect application...');
  const effectResult = await effectsManager.applyEffect('bassboost', 75);
  console.log('Effect result:', effectResult);
  
  // Test invalid effect
  console.log('\n5. Testing invalid effect...');
  const invalidResult = await effectsManager.applyEffect('invalideffect');
  console.log('Invalid effect result:', invalidResult);
  
  // Test invalid intensity
  console.log('\n6. Testing invalid intensity...');
  const invalidIntensityResult = await effectsManager.applyEffect('bassboost', 150);
  console.log('Invalid intensity result:', invalidIntensityResult);
  
  // Test available effects
  console.log('\n7. Testing available effects...');
  const availableEffects = effectsManager.getAvailableEffects();
  console.log('Available effects count:', availableEffects.length);
  console.log('Sample effect:', availableEffects[0]);
  
  console.log('\n=== Tests Complete ===');
}

// Run tests
testVoting().catch(console.error);