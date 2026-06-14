import os
import math
import struct
import wave
import pygame
from config import *

# Ensure assets directory exists
os.makedirs(os.path.join("assets", "images"), exist_ok=True)
os.makedirs(os.path.join("assets", "sounds"), exist_ok=True)

def generate_background():
    """Generates a retro cyberpunk digital grid background."""
    print("Generating background.png...")
    width, height = SCREEN_WIDTH, SCREEN_HEIGHT
    surface = pygame.Surface((width, height))
    surface.fill(COLOR_BG)
    
    # Draw a grid fading into the distance (perspective floor)
    floor_y = FLOOR_Y
    grid_color = COLOR_GRID
    
    # Draw horizontal grid lines (perspective spacing)
    for i in range(15):
        # Exponential spacing to simulate perspective
        y = floor_y + int((height - floor_y) * (i / 14.0) ** 2)
        # Glow effect
        thickness = 1 + i // 4
        pygame.draw.line(surface, grid_color, (0, y), (width, y), thickness)
        
    # Draw vertical perspective lines vanishing at center-top
    vanish_x = width // 2
    vanish_y = floor_y - 100
    for x in range(-width, 2 * width, 80):
        pygame.draw.line(surface, grid_color, (vanish_x, vanish_y), (x, height), 1)

    # Draw neon mountains/wireframe in the background
    mountain_points = [
        (0, floor_y),
        (200, floor_y - 120),
        (350, floor_y - 60),
        (550, floor_y - 200),
        (750, floor_y - 80),
        (950, floor_y - 180),
        (1100, floor_y - 100),
        (width, floor_y)
    ]
    pygame.draw.lines(surface, (60, 20, 100), False, mountain_points, 2)
    for pt in mountain_points[1:-1]:
        pygame.draw.circle(surface, (100, 30, 160), pt, 4)

    # Draw code rain/symbols floating in the sky
    font = pygame.font.SysFont("Courier New", 14, bold=True)
    code_snippets = [
        "import fatal_syntax as fs",
        "def compile_player(p):",
        "  try: strike()",
        "  except Blocked:",
        "    return 0",
        "0x00FF8C20",
        "segmentation_fault",
        "nullptr_deref",
        "while Alive:",
        "  fight()",
        "sys.exit(0)"
    ]
    
    import random
    random.seed(42) # Deterministic for consistent generation
    for i, code in enumerate(code_snippets):
        x = random.randint(50, width - 250)
        y = random.randint(30, floor_y - 150)
        alpha = random.randint(30, 100)
        text_surf = font.render(code, True, (COLOR_GRID[0] * alpha // 100, COLOR_GRID[1] * alpha // 100, COLOR_GRID[2] * alpha // 100))
        surface.blit(text_surf, (x, y))

    # Save to disk
    pygame.image.save(surface, os.path.join("assets", "images", "background.png"))
    print("Background generated successfully!")

def draw_cyber_fighter(color, state, frame_idx, size=128):
    """Draws a themed cyberpunk code fighter onto a square surface.
       P1 is Cyan (Compiler), P2 is Pink (Syntax Error)."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    
    # Character parameters based on state and frame
    center_x = size // 2
    base_y = size - 20
    
    # Bobbing for idle state
    bob = 0
    if state == STATE_IDLE:
        bob = int(math.sin(frame_idx * math.pi / 2) * 3)
    
    # Body variables
    head_y = base_y - 75 + bob
    body_y = base_y - 45 + bob
    
    # Colors
    glow_color = (max(0, color[0]-40), max(0, color[1]-40), max(0, color[2]-40))
    outline_color = color
    fill_color = (15, 12, 30) # Dark inside
    
    # Adjust posture based on state
    if state == STATE_JUMP:
        head_y -= 15
        body_y -= 12
    elif state == STATE_HIT:
        head_y += 5
        body_y += 3
        outline_color = COLOR_WHITE if frame_idx % 2 == 0 else color
    elif state == STATE_DEAD:
        # Laying down flat on floor
        head_y = base_y - 15
        body_y = base_y - 10
    elif state == STATE_CROUCH:
        head_y += 25
        body_y += 18
    
    # Draw floor shadow
    if state != STATE_JUMP:
        shadow_w = 40 - (4 if state == STATE_DEAD else bob)
        pygame.draw.ellipse(surf, (15, 10, 25, 100), (center_x - shadow_w//2, base_y - 5, shadow_w, 10))

    if state == STATE_DEAD:
        # Draw dead code pieces scattered
        # Draw body lying down
        pygame.draw.rect(surf, outline_color, (center_x - 30, base_y - 20, 60, 15), 2, border_radius=4)
        pygame.draw.circle(surf, outline_color, (center_x + 35, base_y - 15), 10, 2)
        # Dead eyes
        font = pygame.font.SysFont("Courier New", 12, bold=True)
        t1 = font.render("X", True, COLOR_PINK)
        t2 = font.render("X", True, COLOR_PINK)
        surf.blit(t1, (center_x + 30, base_y - 21))
        surf.blit(t2, (center_x + 37, base_y - 21))
        return surf

    # 1. DRAW LEGS
    leg_color = outline_color
    if state == STATE_WALK:
        # Walk cycling legs
        phase = frame_idx * (math.pi / 2)
        left_foot_x = center_x - 15 + int(math.sin(phase) * 12)
        right_foot_x = center_x + 15 - int(math.sin(phase) * 12)
        # Left leg
        pygame.draw.line(surf, leg_color, (center_x - 8, body_y + 15), (left_foot_x, base_y), 3)
        # Right leg
        pygame.draw.line(surf, leg_color, (center_x + 8, body_y + 15), (right_foot_x, base_y), 3)
    elif state == STATE_JUMP:
        # Legs bent in mid-air
        pygame.draw.lines(surf, leg_color, False, [(center_x - 8, body_y + 15), (center_x - 14, base_y - 15), (center_x - 10, base_y - 8)], 3)
        pygame.draw.lines(surf, leg_color, False, [(center_x + 8, body_y + 15), (center_x + 14, base_y - 15), (center_x + 10, base_y - 8)], 3)
    elif state == STATE_HIT:
        # Recoiling legs
        pygame.draw.line(surf, leg_color, (center_x - 8, body_y + 15), (center_x - 22, base_y), 3)
        pygame.draw.line(surf, leg_color, (center_x + 8, body_y + 15), (center_x - 5, base_y), 3)
    elif state == STATE_CROUCH:
        # Legs bent deeply for crouching
        pygame.draw.lines(surf, leg_color, False, [(center_x - 8, body_y + 10), (center_x - 18, base_y - 8), (center_x - 12, base_y)], 3)
        pygame.draw.lines(surf, leg_color, False, [(center_x + 8, body_y + 10), (center_x + 18, base_y - 8), (center_x + 12, base_y)], 3)
    else:
        # Stand legs
        pygame.draw.line(surf, leg_color, (center_x - 8, body_y + 15), (center_x - 12, base_y), 3)
        pygame.draw.line(surf, leg_color, (center_x + 8, body_y + 15), (center_x + 12, base_y), 3)

    # 2. DRAW BODY (represented by coding blocks/brackets)
    # Background glow for body
    pygame.draw.rect(surf, fill_color, (center_x - 16, body_y - 15, 32, 32), border_radius=6)
    pygame.draw.rect(surf, outline_color, (center_x - 16, body_y - 15, 32, 32), 2, border_radius=6)
    
    # Inside details (glowing PC traces/lines)
    pygame.draw.line(surf, glow_color, (center_x - 10, body_y - 5), (center_x + 10, body_y - 5), 1)
    pygame.draw.line(surf, glow_color, (center_x - 10, body_y + 5), (center_x + 10, body_y + 5), 1)
    pygame.draw.line(surf, glow_color, (center_x, body_y - 10), (center_x, body_y + 10), 1)

    # 3. DRAW HEAD (Glowing screen/circle)
    pygame.draw.circle(surf, fill_color, (center_x, head_y), 15)
    pygame.draw.circle(surf, outline_color, (center_x, head_y), 15, 2)
    # Glow ring
    pygame.draw.circle(surf, glow_color, (center_x, head_y), 17, 1)

    # Face details (eyes as syntax elements: e.g. < > or { } or ; )
    font = pygame.font.SysFont("Courier New", 12, bold=True)
    if state == STATE_HIT:
        eye_text = ">_<"
    elif state == STATE_BLOCK:
        eye_text = "[-]"
    elif state in (STATE_ATTACK_LIGHT, STATE_ATTACK_HEAVY):
        eye_text = "O_O"
    else:
        eye_text = "0_0" if color == COLOR_CYAN else "1_0"
        
    eyes = font.render(eye_text, True, outline_color)
    surf.blit(eyes, (center_x - eyes.get_width()//2, head_y - 7))

    # 4. DRAW ARMS & WEAPONS BASED ON STATE
    arm_color = outline_color
    if state == STATE_BLOCK:
        # Translucent shield in front (facing right by default)
        shield_surf = pygame.Surface((24, 70), pygame.SRCALPHA)
        # Draw neon brackets [ ] for shield
        pygame.draw.rect(shield_surf, (color[0], color[1], color[2], 50), (4, 0, 16, 70), border_radius=8)
        pygame.draw.rect(shield_surf, color, (4, 0, 16, 70), 2, border_radius=8)
        # Shield pattern (brackets)
        s_font = pygame.font.SysFont("Courier New", 14, bold=True)
        txt = s_font.render("{ }", True, color)
        shield_surf.blit(txt, (2, 25))
        surf.blit(shield_surf, (center_x + 10, body_y - 35))
        
        # Arm holding shield
        pygame.draw.line(surf, arm_color, (center_x + 8, body_y - 5), (center_x + 18, body_y - 5), 3)
    
    elif state == STATE_ATTACK_LIGHT:
        # Quick punch (arm extended forward)
        # Frame 0: Wind up, Frame 1-2: Punch out, Frame 3: Return
        if frame_idx in (1, 2):
            # Arm fully extended to the right
            pygame.draw.line(surf, arm_color, (center_x + 8, body_y - 5), (center_x + 35, body_y - 8), 3)
            # Glowing parenthesis fist
            fist_font = pygame.font.SysFont("Courier New", 20, bold=True)
            fist_symbol = "}" if color == COLOR_CYAN else ";"
            fist_txt = fist_font.render(fist_symbol, True, color)
            surf.blit(fist_txt, (center_x + 34, body_y - 18))
        else:
            # Preparing arm
            pygame.draw.line(surf, arm_color, (center_x + 8, body_y - 5), (center_x + 18, body_y - 10), 3)
            pygame.draw.line(surf, arm_color, (center_x + 18, body_y - 10), (center_x + 12, body_y + 2), 3)
            
    elif state == STATE_ATTACK_HEAVY:
        # Giant slash with syntax sword
        # Frame 0: Windup high back, Frame 1: Slash sweep, Frame 2: Extension, Frame 3: Rest
        if frame_idx == 0:
            # Wind up: sword raised high behind
            pygame.draw.line(surf, arm_color, (center_x - 8, body_y - 5), (center_x - 20, body_y - 30), 3)
            # Glowing sword tip
            pygame.draw.line(surf, color, (center_x - 20, body_y - 30), (center_x - 5, body_y - 50), 4)
        elif frame_idx in (1, 2):
            # Extended slash! Giant neon sword blade pointing forward/down
            pygame.draw.line(surf, arm_color, (center_x + 8, body_y - 5), (center_x + 30, body_y - 5), 3)
            # Giant blade
            # For P1 (Compiler) it's a huge code compiler symbol: </>
            # For P2 (Syntax Error) it's a huge error code: ERROR / NULL
            sword_w, sword_h = 55, 14
            sword_surf = pygame.Surface((sword_w, sword_h), pygame.SRCALPHA)
            pygame.draw.polygon(sword_surf, (color[0], color[1], color[2], 120), [(0, 7), (10, 0), (50, 2), (55, 7), (50, 12), (10, 14)])
            pygame.draw.polygon(sword_surf, color, [(0, 7), (10, 0), (50, 2), (55, 7), (50, 12), (10, 14)], 2)
            
            # Label
            sword_font = pygame.font.SysFont("Courier New", 10, bold=True)
            txt_lbl = "compile" if color == COLOR_CYAN else "FATAL"
            lbl = sword_font.render(txt_lbl, True, COLOR_WHITE)
            sword_surf.blit(lbl, (10, 1))
            
            # Rotate sword slightly based on frame for swinging look
            angle = -15 if frame_idx == 1 else 10
            rotated_sword = pygame.transform.rotate(sword_surf, angle)
            surf.blit(rotated_sword, (center_x + 20, body_y - 15))
        else:
            # Recovery
            pygame.draw.line(surf, arm_color, (center_x + 8, body_y - 5), (center_x + 18, body_y + 10), 3)
            
    else:
        # Default arms (idle/walking sway)
        # Left arm
        left_arm_y = body_y + int(math.sin(frame_idx * math.pi / 2) * 2)
        pygame.draw.line(surf, arm_color, (center_x - 12, body_y - 5), (center_x - 22, left_arm_y), 2)
        # Right arm
        right_arm_y = body_y - int(math.sin(frame_idx * math.pi / 2) * 2)
        pygame.draw.line(surf, arm_color, (center_x + 12, body_y - 5), (center_x + 22, right_arm_y), 2)

    return surf

def generate_spritesheet(filename, color):
    """Generates a complete sprite sheet image containing all animations."""
    print(f"Generating sprite sheet {filename}...")
    frame_size = 128
    
    # 9 states (rows), up to 4 frames (columns)
    states = [
        STATE_IDLE,          # Row 0 (4 frames)
        STATE_WALK,          # Row 1 (4 frames)
        STATE_JUMP,          # Row 2 (4 frames)
        STATE_ATTACK_LIGHT,  # Row 3 (4 frames)
        STATE_ATTACK_HEAVY,  # Row 4 (4 frames)
        STATE_BLOCK,         # Row 5 (2 frames, pad to 4)
        STATE_HIT,           # Row 6 (3 frames, pad to 4)
        STATE_DEAD,          # Row 7 (4 frames)
        STATE_CROUCH         # Row 8 (4 frames)
    ]
    
    sheet_width = frame_size * 4
    sheet_height = frame_size * len(states)
    
    spritesheet = pygame.Surface((sheet_width, sheet_height), pygame.SRCALPHA)
    
    for row_idx, state in enumerate(states):
        # Determine how many unique frames this state has
        if state == STATE_BLOCK:
            num_frames = 2
        elif state == STATE_HIT:
            num_frames = 3
        else:
            num_frames = 4
            
        for col_idx in range(4):
            # If col_idx exceeds unique frames, duplicate the last frame
            frame_to_draw = min(col_idx, num_frames - 1)
            frame_surf = draw_cyber_fighter(color, state, frame_to_draw)
            
            x = col_idx * frame_size
            y = row_idx * frame_size
            spritesheet.blit(frame_surf, (x, y))
            
    pygame.image.save(spritesheet, filename)
    print(f"Sprite sheet {filename} generated successfully!")

# SOUND GENERATION HELPER
def generate_sfx_wave(filename, duration, freq_func, amp_func=None, sample_rate=22050):
    """Generates a synthesized WAV file using frequency and amplitude functions."""
    num_samples = int(duration * sample_rate)
    samples = []
    
    phase = 0.0
    for i in range(num_samples):
        t = i / sample_rate
        
        # Get frequency and amplitude at this time
        freq = freq_func(t)
        amp = amp_func(t) if amp_func else (1.0 - t / duration) # Default linear decay
        
        # Accumulate phase to avoid pitch discontinuities
        phase += 2.0 * math.pi * freq / sample_rate
        
        # Synthesize sine wave
        sample_val = math.sin(phase) * amp
        
        # Add some noise for texture in some sounds (whooshes, hits)
        samples.append(sample_val)
        
    write_wave_file(filename, samples, sample_rate)

def write_wave_file(filename, samples, sample_rate=22050):
    with wave.open(filename, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        for s in samples:
            val = max(-1.0, min(1.0, s))
            int_val = int(val * 32767)
            w.writeframes(struct.pack('<h', int_val))

def generate_all_sfx():
    print("Generating sound effects...")
    
    # 1. Whoosh SFX (Light Swing)
    # Fast pitch drop from 700Hz to 150Hz
    generate_sfx_wave(
        os.path.join("assets", "sounds", "whoosh.wav"),
        duration=0.15,
        freq_func=lambda t: 700 - 550 * (t / 0.15),
        amp_func=lambda t: math.sin(t * math.pi / 0.15) * 0.7
    )
    
    # 2. Heavy Whoosh SFX (Heavy Swing)
    # Pitch drop from 400Hz to 80Hz, slightly longer
    generate_sfx_wave(
        os.path.join("assets", "sounds", "heavy_whoosh.wav"),
        duration=0.25,
        freq_func=lambda t: 450 - 350 * (t / 0.25),
        amp_func=lambda t: math.sin(t * math.pi / 0.25) * 0.9
    )
    
    # 3. Hit SFX (Damage impact)
    # Burst of low frequency thump + noise
    sample_rate = 22050
    duration = 0.15
    num_samples = int(duration * sample_rate)
    samples = []
    import random
    random.seed(123)
    for i in range(num_samples):
        t = i / sample_rate
        # Low frequency punch wave
        sine_part = math.sin(2 * math.pi * (150 - 100 * t) * t)
        # Noise part
        noise_part = random.uniform(-1.0, 1.0)
        # Combine
        amp = math.exp(-25.0 * t) # Very rapid exponential decay
        val = (0.4 * sine_part + 0.6 * noise_part) * amp
        samples.append(val)
    write_wave_file(os.path.join("assets", "sounds", "hit.wav"), samples)

    # 4. Block SFX (Ping / Shield reflection)
    # High frequency decaying beep (1200Hz)
    generate_sfx_wave(
        os.path.join("assets", "sounds", "block.wav"),
        duration=0.12,
        freq_func=lambda t: 1200 - 200 * t,
        amp_func=lambda t: math.exp(-15.0 * t) * 0.6
    )

    # 5. Jump SFX
    # Pitch sweep upwards
    generate_sfx_wave(
        os.path.join("assets", "sounds", "jump.wav"),
        duration=0.12,
        freq_func=lambda t: 200 + 600 * (t / 0.12),
        amp_func=lambda t: (1.0 - t / 0.12) * 0.5
    )

    # 6. Land SFX
    # Short low rumble
    generate_sfx_wave(
        os.path.join("assets", "sounds", "land.wav"),
        duration=0.08,
        freq_func=lambda t: 120 - 40 * t,
        amp_func=lambda t: math.exp(-20.0 * t) * 0.5
    )

    # 7. Death SFX
    # Retro dramatic falling scale + noise
    duration = 0.7
    num_samples = int(duration * sample_rate)
    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        # Descending arpeggio
        note_phase = int(t * 10)
        base_freq = 300 - 30 * note_phase
        sine_part = math.sin(2 * math.pi * base_freq * t)
        noise_part = random.uniform(-1.0, 1.0) * 0.3
        amp = (1.0 - t / duration)
        samples.append((sine_part + noise_part) * amp * 0.8)
    write_wave_file(os.path.join("assets", "sounds", "death.wav"), samples)

    # 8. Win SFX
    # Ascending synth chime
    duration = 0.6
    num_samples = int(duration * sample_rate)
    samples = []
    # Major triad: C (261Hz), E (329Hz), G (392Hz), C2 (523Hz)
    notes = [261.63, 329.63, 392.00, 523.25]
    for i in range(num_samples):
        t = i / sample_rate
        # Pick note based on time
        note_idx = min(int(t * len(notes) / duration), len(notes) - 1)
        freq = notes[note_idx]
        sine_part = math.sin(2 * math.pi * freq * t)
        # Add harmonics
        harm_part = 0.5 * math.sin(2 * math.pi * (freq * 2) * t)
        amp = 0.5 * (1.0 - (t % (duration / len(notes))) / (duration / len(notes)))
        samples.append((sine_part + harm_part) * amp)
    write_wave_file(os.path.join("assets", "sounds", "win.wav"), samples)

    # 9. BGM (Looping background music)
    # Generates a 4-bar simple techno loop with a kick beat and a cyber bassline
    print("Generating BGM loop...")
    bgm_dur = 8.0  # 8 seconds long loop
    num_bgm_samples = int(bgm_dur * sample_rate)
    bgm_samples = []
    
    # Bass notes sequence: C, Eb, F, G, C, Eb, Bb, G (each note lasts 1.0 second)
    bass_notes = [130.81, 155.56, 174.61, 196.00, 130.81, 155.56, 233.08, 196.00]
    
    for i in range(num_bgm_samples):
        t = i / sample_rate
        
        # 1. Bassline synth
        note_idx = int(t) % len(bass_notes)
        freq = bass_notes[note_idx]
        
        # LFO filter sweeps
        lfo = 1.0 + 0.3 * math.sin(2 * math.pi * 0.5 * t)
        saw_val = 0.0
        # Sawtooth approximation with 5 harmonics
        for h in range(1, 6):
            saw_val += (1.0 / h) * math.sin(2 * math.pi * freq * h * t * lfo)
        
        # 2. Kick drum (120 BPM = 2 beats per second = kick every 0.5 seconds)
        beat_t = t % 0.5
        kick_freq = 150 * math.exp(-30.0 * beat_t) + 40
        kick_val = math.sin(2 * math.pi * kick_freq * beat_t) * math.exp(-15.0 * beat_t) * 1.2
        
        # 3. Hi-hat noise (every 0.25 seconds, alternating with kick)
        hat_t = t % 0.25
        hat_val = 0.0
        if (int(t / 0.25) % 2) == 1: # Offbeat hi-hat
            hat_val = random.uniform(-1.0, 1.0) * math.exp(-50.0 * hat_t) * 0.15
            
        # Combine everything
        mix = (saw_val * 0.2) + (kick_val * 0.45) + (hat_val * 0.1)
        # Apply master volume clamp
        bgm_samples.append(mix * 0.6)
        
    write_wave_file(os.path.join("assets", "sounds", "bgm.wav"), bgm_samples)
    print("BGM generated successfully!")

def generate_all_assets():
    # Make sure pygame is initialized for font rendering
    pygame.font.init()
    
    # Generate images
    generate_background()
    generate_spritesheet(os.path.join("assets", "images", "p1_spritesheet.png"), COLOR_CYAN)
    generate_spritesheet(os.path.join("assets", "images", "p2_spritesheet.png"), COLOR_PINK)
    
    # Generate sounds
    generate_all_sfx()
    print("All assets successfully generated!")

if __name__ == "__main__":
    # If run directly, generate assets
    generate_all_assets()
