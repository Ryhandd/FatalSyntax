import os
import pygame

class AudioManager:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        self.bgm_playing = False
        self.music_volume = 0.35
        self.sfx_volume = 0.5
        
        # Try to initialize pygame mixer
        try:
            pygame.mixer.init()
            self.enabled = True
            print("Audio system initialized successfully.")
        except Exception as e:
            print(f"Warning: Audio system failed to initialize ({e}). Playing in silent mode.")
            return
            
        # Load sound effects
        sounds_dir = os.path.join("assets", "sounds")
        sound_files = {
            "whoosh": "whoosh.wav",
            "heavy_whoosh": "heavy_whoosh.wav",
            "hit": "hit.wav",
            "block": "block.wav",
            "jump": "jump.wav",
            "land": "land.wav",
            "death": "death.wav",
            "win": "win.wav"
        }
        
        for key, filename in sound_files.items():
            path = os.path.join(sounds_dir, filename)
            if os.path.exists(path):
                try:
                    self.sounds[key] = pygame.mixer.Sound(path)
                    # Set initial volume levels
                    self.apply_sfx_volume_for(key)
                except Exception as e:
                    print(f"Failed to load sound '{key}' at {path}: {e}")
            else:
                print(f"Sound file not found: {path}")

        self.bgm_path = os.path.join(sounds_dir, "bgm.wav")

    def apply_sfx_volume_for(self, key):
        """Helper to apply the current sfx_volume to a sound, with relative adjustments."""
        sound = self.sounds.get(key)
        if not sound:
            return
        if key in ("whoosh", "heavy_whoosh"):
            sound.set_volume(self.sfx_volume * 0.7)
        elif key == "hit":
            sound.set_volume(self.sfx_volume * 1.0)
        elif key == "block":
            sound.set_volume(self.sfx_volume * 0.8)
        elif key == "death":
            sound.set_volume(self.sfx_volume * 1.2)
        elif key == "win":
            sound.set_volume(self.sfx_volume * 1.0)
        else:
            sound.set_volume(self.sfx_volume)

    def set_music_volume(self, volume):
        """Updates BGM volume dynamically (0.0 to 1.0)."""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.enabled and self.bgm_playing:
            try:
                pygame.mixer.music.set_volume(self.music_volume)
            except Exception as e:
                print(f"Error setting music volume: {e}")

    def set_sfx_volume(self, volume):
        """Updates SFX volume for all loaded sound channels dynamically (0.0 to 1.0)."""
        self.sfx_volume = max(0.0, min(1.0, volume))
        if self.enabled:
            for key in self.sounds:
                self.apply_sfx_volume_for(key)

    def play_sound(self, name):
        """Plays a loaded SFX by name."""
        if not self.enabled:
            return
        sound = self.sounds.get(name)
        if sound:
            try:
                sound.play()
            except Exception as e:
                print(f"Error playing sound '{name}': {e}")

    def play_bgm(self):
        """Plays the looping background music."""
        if not self.enabled or not os.path.exists(self.bgm_path):
            return
        try:
            pygame.mixer.music.load(self.bgm_path)
            pygame.mixer.music.set_volume(self.music_volume)
            # Loop indefinitely (-1)
            pygame.mixer.music.play(-1)
            self.bgm_playing = True
            print("BGM playing.")
        except Exception as e:
            print(f"Error playing BGM: {e}")

    def stop_bgm(self):
        """Stops the background music."""
        if not self.enabled:
            return
        try:
            pygame.mixer.music.stop()
            self.bgm_playing = False
        except Exception as e:
            print(f"Error stopping BGM: {e}")

    def stop_all(self):
        """Stops BGM and all playing sound channels."""
        if not self.enabled:
            return
        try:
            pygame.mixer.stop()
            pygame.mixer.music.stop()
            self.bgm_playing = False
        except Exception as e:
            print(f"Error stopping all sounds: {e}")
