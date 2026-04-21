import pygame
import os
from pathlib import Path

class SoundManager:
    def __init__(self, volume=0.5):
        self.volume = volume
        self.sounds = {}
        self.sound_dir = Path(__file__).parent / "assets"
        self.load_sounds()
    
    def load_sounds(self):
        """Load sound files from the assets directory. Create placeholder beeps if files don't exist."""
        sound_names = [
            'human_move',      # Human piece moved
            'ai_move',         # AI piece moved
            'human_capture',   # Human piece captured
            'ai_capture',      # AI piece captured (human loses a piece)
            'human_win',       # Human wins - victorious
            'ai_win',          # AI wins - defeat
            'menu_hover',      # Hover over a menu option
            'menu_click'       # Click a menu option
        ]
        
        for sound_name in sound_names:
            # Try .wav first (better pygame compatibility), then .mp3 and .ogg
            for ext in ['.wav', '.mp3', '.ogg']:
                sound_path = self.sound_dir / f"{sound_name}{ext}"
                if sound_path.exists():
                    try:
                        self.sounds[sound_name] = pygame.mixer.Sound(str(sound_path))
                        self.sounds[sound_name].set_volume(self.volume)
                        break
                    except pygame.error:
                        continue
            else:
                # If no custom sound file found, create a beep
                self._create_beep(sound_name)
    
    def _create_beep(self, sound_name):
        """Create simple beep sounds programmatically"""
        frequencies = {
            'human_move': 400,
            'ai_move': 600,
            'human_capture': 300,
            'ai_capture': 800,
            'human_win': 1000,
            'ai_win': 200,
            'menu_hover': 550,
            'menu_click': 320
        }
        durations = {
            'menu_hover': 80,
            'menu_click': 120,
            'human_move': 200,
            'ai_move': 200,
            'human_capture': 220,
            'ai_capture': 220,
            'human_win': 380,
            'ai_win': 380
        }
        
        freq = frequencies.get(sound_name, 400)
        duration = durations.get(sound_name, 200)
        sample_rate = 22050
        frames = int(duration * sample_rate / 1000)
        
        import math
        import array
        
        arr = array.array('h')
        for i in range(frames):
            sample = int(32767 * 0.3 * math.sin(2 * math.pi * freq * i / sample_rate))
            arr.append(sample)
        
        sound = pygame.mixer.Sound(arr)
        sound.set_volume(self.volume)
        self.sounds[sound_name] = sound
    
    def play(self, sound_name):
        """Play a sound by name"""
        if sound_name in self.sounds:
            self.sounds[sound_name].play()
    
    def set_volume(self, volume):
        """Set volume for all sounds (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.volume)


def create_sound_assets_dir():
    """Create the sounds/assets directory if it doesn't exist"""
    sound_dir = Path(__file__).parent / "assets"
    sound_dir.mkdir(exist_ok=True)
    return sound_dir
