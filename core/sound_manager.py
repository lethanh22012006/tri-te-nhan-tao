import pygame
import math
import array
import random
import os

class SoundManager:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = SoundManager()
        return cls._instance

    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sfx = {}
        self.sample_rate = 22050
        
        # Safe initialization of pygame mixer
        try:
            pygame.mixer.init(frequency=self.sample_rate, size=-16, channels=1)
            self.enabled = True
        except Exception as e:
            print(f"Warning: Audio mixer failed to initialize. Sound is disabled. Error: {e}")
            self.enabled = False
            return
            
        # Load user MP3 files and generate synthesized sound effects
        if self.enabled:
            self._load_user_assets()
            self._generate_synthesized_sfx()

    def _load_user_assets(self):
        # Base paths for user mp3 assets
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sounds_dir = os.path.join(base_dir, "assets", "sounds")
        
        bgm_path = os.path.join(sounds_dir, "âm thanh nền.mp3")
        slash_path = os.path.join(sounds_dir, "Âm thanh chém.mp3")
        click_path = os.path.join(sounds_dir, "Âm thanh click chuột.mp3")
        
        # Load BGM
        try:
            if os.path.exists(bgm_path):
                pygame.mixer.music.load(bgm_path)
                pygame.mixer.music.set_volume(0.4) # balanced background volume
            else:
                print(f"Warning: BGM file not found at {bgm_path}")
        except Exception as e:
            print(f"Warning: Failed to load BGM. Error: {e}")
            
        # Load custom SFX
        try:
            if os.path.exists(slash_path):
                sound = pygame.mixer.Sound(slash_path)
                sound.set_volume(0.6)
                self.sfx["slash"] = sound
            else:
                print(f"Warning: Slash SFX file not found at {slash_path}")
        except Exception as e:
            print(f"Warning: Failed to load slash SFX. Error: {e}")

        try:
            if os.path.exists(click_path):
                sound = pygame.mixer.Sound(click_path)
                sound.set_volume(0.8)
                self.sfx["click"] = sound
            else:
                print(f"Warning: Click SFX file not found at {click_path}")
        except Exception as e:
            print(f"Warning: Failed to load click SFX. Error: {e}")

    def _generate_synthesized_sfx(self):
        # Generates a sound effect from raw sample data
        def make_sound(data_array):
            try:
                return pygame.mixer.Sound(buffer=data_array.tobytes())
            except Exception as e:
                print(f"Warning: Failed to create sound from buffer: {e}")
                return None

        # 1. Glock Laser: frequency sweep high to low
        laser_buf = self._gen_laser()
        laser_snd = make_sound(laser_buf)
        if laser_snd:
            laser_snd.set_volume(0.5)
            self.sfx["laser"] = laser_snd

        # 2. Player Hurt: short pitch drop with rough pulse
        hurt_buf = self._gen_hurt()
        hurt_snd = make_sound(hurt_buf)
        if hurt_snd:
            hurt_snd.set_volume(0.7)
            self.sfx["hurt"] = hurt_snd

        # 3. Monster Defeat: low filter noise explosion
        die_buf = self._gen_monster_die()
        die_snd = make_sound(die_buf)
        if die_snd:
            die_snd.set_volume(0.6)
            self.sfx["monster_die"] = die_snd

        # 4. Quest Accept: melodic major chime arpeggio
        q_accept_buf = self._gen_quest_accept()
        q_accept_snd = make_sound(q_accept_buf)
        if q_accept_snd:
            q_accept_snd.set_volume(0.7)
            self.sfx["quest_accept"] = q_accept_snd

        # 5. Quest Complete: happy triumph chime arpeggio
        q_complete_buf = self._gen_quest_complete()
        q_complete_snd = make_sound(q_complete_buf)
        if q_complete_snd:
            q_complete_snd.set_volume(0.8)
            self.sfx["quest_complete"] = q_complete_snd

        # 6. Coin Shop Purchase: double Mario-style coin ring
        coin_buf = self._gen_coin()
        coin_snd = make_sound(coin_buf)
        if coin_snd:
            coin_snd.set_volume(0.7)
            self.sfx["coin"] = coin_snd

    # --- PCM Generators using 16-bit Signed Shorts ('h') ---
    
    def _gen_laser(self):
        duration = 0.22
        num_samples = int(self.sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        f_start = 1300.0
        f_end = 250.0
        for i in range(num_samples):
            t = i / self.sample_rate
            # Linear frequency slide
            f = f_start + (f_end - f_start) * (t / duration)
            # Integral of f: f_start * t + 0.5 * beta * t^2
            phase = 2 * math.pi * (f_start * t + 0.5 * (f_end - f_start) * (t**2) / duration)
            envelope = 1.0 - (t / duration)
            # Retro square wave
            val = 11000 if math.sin(phase) > 0 else -11000
            buf[i] = int(val * envelope)
        return buf

    def _gen_hurt(self):
        duration = 0.15
        num_samples = int(self.sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        f_start = 200.0
        f_end = 65.0
        for i in range(num_samples):
            t = i / self.sample_rate
            f = f_start + (f_end - f_start) * (t / duration)
            phase = 2 * math.pi * (f_start * t + 0.5 * (f_end - f_start) * (t**2) / duration)
            envelope = 1.0 - (t / duration)
            # Square wave plus noise modulation for retro grunt texture
            val = 14000 if math.sin(phase) > 0 else -14000
            noise = random.randint(-4000, 4000)
            buf[i] = int((val + noise) * envelope)
        return buf

    def _gen_monster_die(self):
        duration = 0.35
        num_samples = int(self.sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        last_val = 0
        for i in range(num_samples):
            t = i / self.sample_rate
            envelope = 1.0 - (t / duration)
            # Low pass filtered white noise for low explosion crash
            noise = random.randint(-18000, 18000)
            val = int(0.85 * last_val + 0.15 * noise)
            last_val = val
            buf[i] = int(val * envelope)
        return buf

    def _gen_quest_accept(self):
        note_dur = 0.11
        notes = [261.63, 329.63, 392.00]  # C4, E4, G4 (Arpeggio)
        num_samples = int(self.sample_rate * note_dur * len(notes))
        buf = array.array('h', [0] * num_samples)
        for idx, freq in enumerate(notes):
            start = int(idx * note_dur * self.sample_rate)
            end = int((idx + 1) * note_dur * self.sample_rate)
            for i in range(start, end):
                t_note = (i - start) / self.sample_rate
                # Retro triangle wave (softer chime sound)
                phase = (t_note * freq) % 1.0
                if phase < 0.25:
                    val = phase * 4.0
                elif phase < 0.75:
                    val = 2.0 - phase * 4.0
                else:
                    val = phase * 4.0 - 4.0
                envelope = 1.0 - (t_note / note_dur)
                buf[i] = int(val * 15000 * envelope)
        return buf

    def _gen_quest_complete(self):
        note_dur = 0.08
        notes = [261.63, 392.00, 523.25, 659.25, 783.99] # C4, G4, C5, E5, G5
        num_samples = int(self.sample_rate * note_dur * len(notes))
        buf = array.array('h', [0] * num_samples)
        for idx, freq in enumerate(notes):
            start = int(idx * note_dur * self.sample_rate)
            end = int((idx + 1) * note_dur * self.sample_rate)
            for i in range(start, end):
                t_note = (i - start) / self.sample_rate
                phase = (t_note * freq) % 1.0
                if phase < 0.25:
                    val = phase * 4.0
                elif phase < 0.75:
                    val = 2.0 - phase * 4.0
                else:
                    val = phase * 4.0 - 4.0
                envelope = 1.0 - (t_note / note_dur) * 0.7
                buf[i] = int(val * 15000 * envelope)
        return buf

    def _gen_coin(self):
        b1_dur = 0.07
        b2_dur = 0.22
        f1 = 987.77  # B5
        f2 = 1318.51 # E6
        s1 = int(self.sample_rate * b1_dur)
        s2 = int(self.sample_rate * b2_dur)
        num_samples = s1 + s2
        buf = array.array('h', [0] * num_samples)
        
        # First beep (B5)
        for i in range(s1):
            t = i / self.sample_rate
            phase = 2 * math.pi * f1 * t
            val = 11000 if math.sin(phase) > 0 else -11000
            env = 1.0 - (t / b1_dur) * 0.2
            buf[i] = int(val * env)
            
        # Second beep (E6)
        for i in range(s2):
            t = i / self.sample_rate
            phase = 2 * math.pi * f2 * t
            val = 11000 if math.sin(phase) > 0 else -11000
            env = 1.0 - (t / b2_dur)
            buf[s1 + i] = int(val * env)
            
        return buf

    # --- Playback Interface ---

    def set_muted(self, muted):
        self.muted = muted
        if not self.enabled:
            return
        try:
            if self.muted:
                pygame.mixer.music.pause()
            else:
                pygame.mixer.music.unpause()
                self.play_bgm()
        except Exception as e:
            print(f"Warning: Failed to toggle BGM mute. Error: {e}")

    def play_bgm(self):
        if not self.enabled or self.muted:
            return
        try:
            if pygame.mixer.music.get_busy():
                return # Already playing BGM
            pygame.mixer.music.play(-1) # Infinite loop
        except Exception as e:
            print(f"Warning: Failed to play BGM. Error: {e}")

    def stop_bgm(self):
        if not self.enabled:
            return
        try:
            pygame.mixer.music.stop()
        except Exception as e:
            print(f"Warning: Failed to stop BGM. Error: {e}")

    def play_sfx(self, name):
        if not self.enabled or self.muted or name not in self.sfx:
            return
        try:
            self.sfx[name].play()
        except Exception as e:
            print(f"Warning: Failed to play SFX '{name}'. Error: {e}")
