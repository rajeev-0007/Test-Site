const config = require('../config');

class AudioEffectsManager {
  constructor() {
    this.effects = {
      bassboost: {
        name: 'bassboost',
        displayName: 'Bass Boost',
        description: 'Enhances low frequencies for deeper bass',
        preset: 'bassboost',
        hasIntensity: true,
        minIntensity: 1,
        maxIntensity: 100,
        defaultIntensity: 50,
        ffmpegFilters: ['bass=g=10']
      },
      nightcore: {
        name: 'nightcore',
        displayName: 'Nightcore',
        description: 'Increases pitch and speed for a high-energy effect',
        preset: 'nightcore',
        hasIntensity: false,
        ffmpegFilters: ['asetrate=48000', 'aresample=48000', 'atempo=1.1']
      },
      vaporwave: {
        name: 'vaporwave',
        displayName: 'Vaporwave',
        description: 'Slows down and lowers pitch for a nostalgic effect',
        preset: 'vaporwave',
        hasIntensity: false,
        ffmpegFilters: ['asetrate=44100*0.8', 'aresample=44100', 'atempo=1.1']
      },
      trebleboost: {
        name: 'trebleboost',
        displayName: 'Treble Boost',
        description: 'Enhances high frequencies for clearer audio',
        preset: 'trebleboost',
        hasIntensity: true,
        minIntensity: 1,
        maxIntensity: 100,
        defaultIntensity: 50,
        ffmpegFilters: ['treble=g=10']
      },
      surround: {
        name: 'surround',
        displayName: 'Surround Sound',
        description: 'Creates a virtual surround sound effect',
        preset: 'surround',
        hasIntensity: true,
        minIntensity: 1,
        maxIntensity: 100,
        defaultIntensity: 50,
        ffmpegFilters: ['surround']
      },
      echo: {
        name: 'echo',
        displayName: 'Echo',
        description: 'Adds an echo effect to the audio',
        preset: 'echo',
        hasIntensity: true,
        minIntensity: 1,
        maxIntensity: 100,
        defaultIntensity: 30,
        ffmpegFilters: ['aecho=0.8:0.9:1000|1800:0.3|0.25']
      },
      reverse: {
        name: 'reverse',
        displayName: 'Reverse',
        description: 'Plays the audio in reverse',
        preset: 'reverse',
        hasIntensity: false,
        ffmpegFilters: ['areverse']
      },
      karaoke: {
        name: 'karaoke',
        displayName: 'Karaoke',
        description: 'Reduces vocals for karaoke-style playback',
        preset: 'karaoke',
        hasIntensity: true,
        minIntensity: 1,
        maxIntensity: 100,
        defaultIntensity: 50,
        ffmpegFilters: ['stereotools=mlev=0.1']
      },
      '8bit': {
        name: '8bit',
        displayName: '8-Bit',
        description: 'Converts audio to retro 8-bit style',
        preset: '8bit',
        hasIntensity: false,
        ffmpegFilters: ['aresample=8000', 'aformat=channel_layouts=mono']
      },
      radio: {
        name: 'radio',
        displayName: 'Radio',
        description: 'Simulates AM/FM radio quality',
        preset: 'radio',
        hasIntensity: false,
        ffmpegFilters: ['highpass=f=300', 'lowpass=f=3400']
      }
    };

    this.currentEffect = null;
    this.currentIntensity = null;
  }

  async applyEffect(effectName, intensity = null) {
    const effect = this.effects[effectName.toLowerCase()];
    
    if (!effect) {
      return {
        success: false,
        error: `Unknown effect "${effectName}". Use !effects to see available effects.`
      };
    }

    // Validate intensity if provided
    if (effect.hasIntensity && intensity !== null) {
      if (isNaN(intensity) || intensity < effect.minIntensity || intensity > effect.maxIntensity) {
        return {
          success: false,
          error: `Invalid intensity for ${effect.displayName}. Must be between ${effect.minIntensity} and ${effect.maxIntensity}.`
        };
      }
    }

    // Set intensity (use default if not provided and effect has intensity)
    const finalIntensity = effect.hasIntensity 
      ? (intensity || effect.defaultIntensity)
      : null;

    try {
      // Generate FFmpeg filters based on intensity
      const filters = this.generateFilters(effect, finalIntensity);
      
      // In a real implementation, you would apply these filters to the audio stream
      // For this example, we'll just store the current effect
      this.currentEffect = effect;
      this.currentIntensity = finalIntensity;

      return {
        success: true,
        effect: effect.name,
        displayName: effect.displayName,
        intensity: finalIntensity,
        preset: effect.preset,
        filters: filters
      };
    } catch (error) {
      console.error('Effect application error:', error);
      return {
        success: false,
        error: `Failed to apply ${effect.displayName} effect.`
      };
    }
  }

  generateFilters(effect, intensity) {
    let filters = [...effect.ffmpegFilters];

    if (effect.hasIntensity && intensity !== null) {
      // Adjust filter parameters based on intensity
      const intensityRatio = intensity / 100;

      switch (effect.name) {
        case 'bassboost':
          filters = [`bass=g=${2 + intensityRatio * 18}`]; // 2-20 gain range
          break;
        case 'trebleboost':
          filters = [`treble=g=${2 + intensityRatio * 18}`]; // 2-20 gain range
          break;
        case 'surround':
          filters = [`surround=0.5`]; // Fixed surround effect
          break;
        case 'echo':
          const delay = 500 + (intensityRatio * 1500); // 500-2000ms delay
          const decay = 0.2 + (intensityRatio * 0.6); // 0.2-0.8 decay
          filters = [`aecho=0.8:0.9:${delay}:${delay}:${decay}:${decay * 0.8}`];
          break;
        case 'karaoke':
          const level = 0.05 + (intensityRatio * 0.15); // 0.05-0.2 level
          filters = [`stereotools=mlev=${level}`];
          break;
        default:
          // Use default filters for other effects
          break;
      }
    }

    return filters;
  }

  getAvailableEffects() {
    return Object.values(this.effects).map(effect => ({
      name: effect.name,
      displayName: effect.displayName,
      description: effect.description,
      preset: effect.preset,
      hasIntensity: effect.hasIntensity,
      minIntensity: effect.minIntensity,
      maxIntensity: effect.maxIntensity,
      defaultIntensity: effect.defaultIntensity
    }));
  }

  getCurrentEffect() {
    return {
      effect: this.currentEffect,
      intensity: this.currentIntensity
    };
  }

  removeEffect() {
    const previousEffect = this.currentEffect;
    this.currentEffect = null;
    this.currentIntensity = null;
    
    return {
      success: true,
      previousEffect: previousEffect
    };
  }

  // Method to validate effect parameters
  validateEffectParameters(effectName, intensity) {
    const effect = this.effects[effectName.toLowerCase()];
    
    if (!effect) {
      return {
        valid: false,
        error: `Unknown effect "${effectName}"`
      };
    }

    if (effect.hasIntensity && intensity !== undefined) {
      if (isNaN(intensity)) {
        return {
          valid: false,
          error: `Intensity must be a number for ${effect.displayName}`
        };
      }

      if (intensity < effect.minIntensity || intensity > effect.maxIntensity) {
        return {
          valid: false,
          error: `Intensity for ${effect.displayName} must be between ${effect.minIntensity} and ${effect.maxIntensity}`
        };
      }
    }

    return { valid: true };
  }

  // Method to get effect information for help commands
  getEffectInfo(effectName) {
    const effect = this.effects[effectName.toLowerCase()];
    
    if (!effect) {
      return null;
    }

    return {
      name: effect.name,
      displayName: effect.displayName,
      description: effect.description,
      preset: effect.preset,
      hasIntensity: effect.hasIntensity,
      minIntensity: effect.minIntensity,
      maxIntensity: effect.maxIntensity,
      defaultIntensity: effect.defaultIntensity,
      usage: effect.hasIntensity 
        ? `!effect ${effect.name} [intensity (${effect.minIntensity}-${effect.maxIntensity})]`
        : `!effect ${effect.name}`
    };
  }

  // Method to search effects by name or description
  searchEffects(query) {
    const queryLower = query.toLowerCase();
    return Object.values(this.effects).filter(effect => 
      effect.name.includes(queryLower) || 
      effect.displayName.toLowerCase().includes(queryLower) ||
      effect.description.toLowerCase().includes(queryLower)
    );
  }
}

module.exports = AudioEffectsManager;