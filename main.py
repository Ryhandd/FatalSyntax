import os
import sys
import random
import pygame
from config import *

# 1. Automatic Asset Check & Generation
assets_missing = False
required_images = ["background.png", "p1_spritesheet.png", "p2_spritesheet.png"]
required_sounds = ["bgm.wav", "whoosh.wav", "heavy_whoosh.wav", "hit.wav", "block.wav", "jump.wav", "land.wav", "death.wav", "win.wav"]

images_dir = os.path.join("assets", "images")
sounds_dir = os.path.join("assets", "sounds")

if not os.path.exists(images_dir) or not os.path.exists(sounds_dir):
    assets_missing = True
else:
    for img in required_images:
        if not os.path.exists(os.path.join(images_dir, img)):
            assets_missing = True
            break
    for snd in required_sounds:
        if not os.path.exists(os.path.join(sounds_dir, snd)):
            assets_missing = True
            break

if assets_missing:
    print("Required game assets are missing or incomplete. Triggering asset_generator.py...")
    from asset_generator import generate_all_assets
    generate_all_assets()

# Import game components
from audio import AudioManager
from particles import ParticleManager
from stage import Stage
from fighter import Fighter
from ui import UI

def update_cpu_ai(cpu, player, current_time):
    """Pro-level reactive CPU AI for Player 2 (Syntax Error)."""
    # 1. Lock movements if in HIT/DEAD state
    if cpu.state in (STATE_HIT, STATE_DEAD) or cpu.hit_stun_timer > current_time:
        return
        
    # 2. Lock movements if currently mid-attack (allows attack animations and hitboxes to complete)
    if cpu.state in (STATE_ATTACK_LIGHT, STATE_ATTACK_HEAVY):
        cpu.vx = 0
        return
        
    # Reset horizontal speed
    cpu.vx = 0
    
    # Calculate horizontal distance to player
    dx = (player.x + player.width // 2) - (cpu.x + cpu.width // 2)
    dist = abs(dx)
    
    # Determine movement direction
    move_dir = 1 if dx > 0 else -1
    
    # 2.5 Smart Duck/Crouch against incoming projectiles or heavy attacks (K / I)
    has_incoming_heavy = False
    for proj in player.projectiles:
        is_threat = False
        if proj.vx > 0: # Projectile moving right
            if proj.x < cpu.x + cpu.width + 30:
                is_threat = True
        else: # Projectile moving left
            if proj.x > cpu.x - 30:
                is_threat = True
                
        if is_threat:
            if abs(proj.x - (cpu.x + cpu.width // 2)) < 320:
                has_incoming_heavy = True
                break
                
    # React to melee heavy attack (K) if in close range
    if player.state == STATE_ATTACK_HEAVY and dist < 200:
        has_incoming_heavy = True
        
    if has_incoming_heavy and cpu.is_grounded:
        # If already crouching, maintain it to dodge the incoming threat completely
        if cpu.state == STATE_CROUCH:
            cpu.vx = 0
            return
        # Enforce a 5-second (5000ms) cooldown on initiating new crouch dodges
        if current_time - cpu.last_crouch_dodge_time > 5000:
            # Roll reaction rate to start crouching (8% per frame simulates human reaction delay & error)
            if random.random() < 0.08:
                cpu.set_state(STATE_CROUCH)
                cpu.last_crouch_dodge_time = current_time
                cpu.vx = 0
                return
    # 3. Smart Anti-Air Reaction
    # If the player is in the air jumping, and is relatively close
    if not player.is_grounded and dist < 180 and cpu.is_grounded:
        # 30% chance to jump up and intercept with an air attack
        if random.random() < 0.30 and current_time > cpu.attack_cooldown_timer:
            cpu.vy = JUMP_FORCE
            cpu.is_grounded = False
            cpu.set_state(STATE_JUMP)
            cpu.vx = move_dir * MOVE_SPEED
            cpu.audio.play_sound("jump")
            cpu.particles.spawn_dust(cpu.x + cpu.width // 2, FLOOR_Y)
            return
        # 30% chance to position for a heavy anti-air strike as player lands
        elif random.random() < 0.30 and dist < 120 and current_time > cpu.attack_cooldown_timer:
            cpu.set_state(STATE_ATTACK_HEAVY)
            cpu.attack_cooldown_timer = current_time + HEAVY_COOLDOWN
            cpu.audio.play_sound("heavy_whoosh")
            cpu.has_hit_this_attack = False
            cpu.has_thrown_projectile = False
            return
            
    # 4. Air State Actions
    # If the CPU is in the air (jumping), try to attack the player
    if not cpu.is_grounded:
        # Move horizontally towards player while falling/jumping
        cpu.vx = move_dir * MOVE_SPEED
        # Attack mid-air if close and cooldown is ready
        if dist < 110 and current_time > cpu.attack_cooldown_timer:
            cpu.set_state(STATE_ATTACK_LIGHT)
            cpu.attack_cooldown_timer = current_time + LIGHT_COOLDOWN
            cpu.audio.play_sound("whoosh")
            cpu.has_hit_this_attack = False
        return

    # 5. Ground State Actions
    if cpu.char_type == CHAR_SCRIPT_KIDDIE:
        # --- RANGED (SCRIPT_KIDDIE) AI ---
        is_player_attacking = player.state in (STATE_ATTACK_LIGHT, STATE_ATTACK_HEAVY)
        
        # A. Block if close and player attacks
        if dist < 160 and is_player_attacking and random.random() < 0.85:
            cpu.set_state(STATE_BLOCK)
            retreat_dir = -1 if cpu.facing_right else 1
            cpu.vx = retreat_dir * (MOVE_SPEED * 0.3)
            return

        # B. Close-quarters pressure escape
        if dist <= 150:
            if current_time > cpu.attack_cooldown_timer:
                # 70% chance to punch opponent away, 30% chance to back-jump away
                if random.random() < 0.70:
                    cpu.set_state(STATE_ATTACK_LIGHT)
                    cpu.attack_cooldown_timer = current_time + LIGHT_COOLDOWN
                    cpu.audio.play_sound("whoosh")
                    cpu.has_hit_this_attack = False
                else:
                    cpu.vy = JUMP_FORCE * 0.85
                    cpu.is_grounded = False
                    cpu.set_state(STATE_JUMP)
                    cpu.vx = (-move_dir) * MOVE_SPEED
                    cpu.audio.play_sound("jump")
                    cpu.particles.spawn_dust(cpu.x + cpu.width // 2, FLOOR_Y)
            else:
                # Cooldown active: Back off quickly
                cpu.vx = (-move_dir) * MOVE_SPEED
                cpu.set_state(STATE_WALK)
            return

        # C. Sweet Zoning Zone (150 < dist < 450)
        elif 150 < dist < 450:
            if current_time > cpu.attack_cooldown_timer:
                # 1.5% chance per frame to throw shuriken (much less spammy, approx. once every 1-2 seconds)
                if random.random() < 0.015:
                    cpu.set_state(STATE_ATTACK_HEAVY)
                    cpu.attack_cooldown_timer = current_time + HEAVY_COOLDOWN
                    cpu.audio.play_sound("heavy_whoosh")
                    cpu.has_hit_this_attack = False
                    cpu.has_thrown_projectile = False
                    return
            
            # Maintain the spacing: step back if player is coming in
            player_moving_closer = (player.vx > 0 and cpu.x > player.x) or (player.vx < 0 and cpu.x < player.x)
            if player_moving_closer:
                cpu.vx = (-move_dir) * (MOVE_SPEED * 0.7)
                cpu.set_state(STATE_WALK)
            else:
                if random.random() < 0.15:
                    cpu.set_state(STATE_IDLE)
                else:
                    cpu.vx = (-move_dir) * (MOVE_SPEED * 0.4)
                    cpu.set_state(STATE_WALK)
            return

        # D. Extreme Long Range (dist >= 450)
        else:
            cpu.vx = move_dir * MOVE_SPEED
            cpu.set_state(STATE_WALK)
            
            # Throw shurikens on approach (0.8% chance per frame)
            if current_time > cpu.attack_cooldown_timer and random.random() < 0.008:
                cpu.set_state(STATE_ATTACK_HEAVY)
                cpu.attack_cooldown_timer = current_time + HEAVY_COOLDOWN
                cpu.audio.play_sound("heavy_whoosh")
                cpu.has_hit_this_attack = False
                cpu.has_thrown_projectile = False
            return

    else:
        # --- MELEE (COMPILER) AI ---
        if dist > 115:
            # Far range: Pursue the player aggressively
            cpu.vx = move_dir * MOVE_SPEED
            cpu.set_state(STATE_WALK)
            
            # Occasional dash-jump forward to close distance (0.7% chance per frame)
            if random.random() < 0.007 and cpu.is_grounded:
                cpu.vy = JUMP_FORCE * 0.95
                cpu.is_grounded = False
                cpu.set_state(STATE_JUMP)
                cpu.vx = move_dir * (MOVE_SPEED * 1.2)
                cpu.audio.play_sound("jump")
                cpu.particles.spawn_dust(cpu.x + cpu.width // 2, FLOOR_Y)
                
        else:
            # Close range combat: Attack, Block, or Counter
            is_player_attacking = player.state in (STATE_ATTACK_LIGHT, STATE_ATTACK_HEAVY)
            
            # High block rate against incoming player attacks (80% chance)
            if is_player_attacking and random.random() < 0.80:
                cpu.set_state(STATE_BLOCK)
                retreat_dir = -1 if cpu.facing_right else 1
                cpu.vx = retreat_dir * (MOVE_SPEED * 0.25)
            else:
                # Player is open! Unleash aggressive counter attack
                if current_time > cpu.attack_cooldown_timer:
                    # 65% chance for fast light attack, 35% chance for high damage heavy attack
                    if random.random() < 0.65:
                        cpu.set_state(STATE_ATTACK_LIGHT)
                        cpu.attack_cooldown_timer = current_time + LIGHT_COOLDOWN
                        cpu.audio.play_sound("whoosh")
                        cpu.has_hit_this_attack = False
                    else:
                        cpu.set_state(STATE_ATTACK_HEAVY)
                        cpu.attack_cooldown_timer = current_time + HEAVY_COOLDOWN
                        cpu.audio.play_sound("heavy_whoosh")
                        cpu.has_hit_this_attack = False
                        cpu.has_thrown_projectile = False
                else:
                    # Cooldown active: weave back and forth/dodge
                    if random.random() < 0.35:
                        cpu.set_state(STATE_IDLE)
                    else:
                        # Move slightly backward to bait player attacks
                        retreat_dir = -1 if cpu.facing_right else 1
                        cpu.vx = retreat_dir * (MOVE_SPEED * 0.5)
                        cpu.set_state(STATE_WALK)

def main():
    # 2. Initialize Pygame Systems
    pygame.init()
    pygame.mixer.init()
    
    # Supported display resolutions & states (capped at 1280x720)
    resolutions = [(854, 480), (1024, 576), (1280, 720)]
    res_idx = 2 # Default: 1280x720 (HD)
    is_fullscreen = False
    
    # Helper to apply screen options
    def apply_video_settings():
        if is_fullscreen:
            # Auto-detect desktop resolution
            info = pygame.display.Info()
            w = info.current_w if info.current_w > 0 else 1280
            h = info.current_h if info.current_h > 0 else 720
            flags = pygame.FULLSCREEN
        else:
            w, h = resolutions[res_idx]
            flags = 0
        return pygame.display.set_mode((w, h), flags)
    
    # Screen setup
    screen = apply_video_settings()
    pygame.display.set_caption("Fatal Syntax")
    
    # Try to set window icon if present
    try:
        icon_path = os.path.join("assets", "images", "window_icon.png")
        if os.path.exists(icon_path):
            icon_surf = pygame.image.load(icon_path)
            pygame.display.set_icon(icon_surf)
    except Exception as e:
        print("Warning: Gagal memuat ikon jendela:", e)
    
    # Virtual rendering canvas (locked at 1280x720 coordinates internally)
    canvas = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    
    clock = pygame.time.Clock()
    
    # 3. Instantiate Managers and Stage
    audio = AudioManager()
    particles = ParticleManager()
    stage = Stage()
    ui = UI()
    
    # Start looping background music
    audio.play_bgm()
    
    # 4. Define Character Spawn Positions
    p1_spawn_x = 220
    p2_spawn_x = SCREEN_WIDTH - 220 - 128
    spawn_y = FLOOR_Y - 128
    
    # Instantiate Players
    p1 = Fighter(
        x=p1_spawn_x,
        y=spawn_y,
        is_p1=True,
        color=COLOR_CYAN,
        spritesheet_path=os.path.join("assets", "images", "p1_spritesheet.png"),
        controls=P1_KEYS,
        audio_manager=audio,
        particle_manager=particles,
        stage=stage
    )
    
    p2 = Fighter(
        x=p2_spawn_x,
        y=spawn_y,
        is_p1=False,
        color=COLOR_PINK,
        spritesheet_path=os.path.join("assets", "images", "p2_spritesheet.png"),
        controls=P2_KEYS,
        audio_manager=audio,
        particle_manager=particles,
        stage=stage
    )
    
    # 5. Global Game Screens / States
    G_STATE_MENU = "MAIN_MENU"
    G_STATE_CHAR_SELECT = "CHAR_SELECT"
    G_STATE_SETTINGS = "SETTINGS"
    G_STATE_PLAYING = "PLAYING"
    G_STATE_PAUSED = "PAUSED"
    
    game_state = G_STATE_MENU
    
    # Menu Config
    main_menu_items = [
        "PLAYER vs PLAYER",
        "PLAYER vs CPU",
        "TRAINING MODE",
        "SETTINGS",
        "EXIT"
    ]
    main_menu_idx = 0
    
    pause_menu_items = [
        "CONTINUE",
        "RESTART",
        "SETTINGS",
        "MAIN MENU",
        "EXIT"
    ]
    pause_menu_idx = 0
    
    game_over_menu_items = [
        "RETRY",
        "SETTINGS",
        "MAIN MENU",
        "EXIT"
    ]
    is_game_over_pause = False
    
    settings_menu_items = [
        "BGM MUSIC VOLUME",
        "SFX AUDIO VOLUME",
        "SCREEN RESOLUTION",
        "DISPLAY MODE",
        "CONFIRM & RETURN"
    ]
    settings_menu_idx = 0
    settings_prev_state = G_STATE_MENU
    
    # Character select variables
    p1_char_idx = 0       # 0 = COMPILER, 1 = SCRIPT_KIDDIE
    p2_char_idx = 1
    p1_chosen = False
    p2_chosen = False
    char_select_rects = []
    
    # Combat Match States (inside G_STATE_PLAYING)
    STATE_INTRO = "INTRO"
    STATE_FIGHT = "FIGHT"
    STATE_ROUND_OVER = "ROUND_OVER"
    
    match_state = STATE_INTRO
    intro_start_time = pygame.time.get_ticks()
    
    match_timer = 99.0
    timer_start_time = 0
    pause_start_time = 0
    round_over_start_time = 0
    
    # Mode flags
    is_ai_mode = False
    is_training_mode = False
    
    # Combo trackers
    p1_combo = 0
    p2_combo = 0
    p1_combo_timer = 0
    p2_combo_timer = 0
    
    winner_name = ""
    winner_color = COLOR_WHITE
    win_sound_played = False
    
    # Interactive mouse variables
    menu_rects = []
    pause_rects = []
    settings_rects = []
    mus_l_rect = pygame.Rect(0, 0, 0, 0)
    mus_r_rect = pygame.Rect(0, 0, 0, 0)
    sfx_l_rect = pygame.Rect(0, 0, 0, 0)
    sfx_r_rect = pygame.Rect(0, 0, 0, 0)
    res_l_rect = pygame.Rect(0, 0, 0, 0)
    res_r_rect = pygame.Rect(0, 0, 0, 0)
    mode_l_rect = pygame.Rect(0, 0, 0, 0)
    mode_r_rect = pygame.Rect(0, 0, 0, 0)
    
    # Game Loop
    running = True
    while running:
        current_time = pygame.time.get_ticks()
        
        # --- MOUSE HOVER NAVIGATION ---
        # Map physical mouse position coordinates back into the virtual 1280x720 canvas coordinates
        actual_w, actual_h = screen.get_size()
        mx, my = pygame.mouse.get_pos()
        virtual_mouse_pos = (int(mx * (1280.0 / actual_w)), int(my * (720.0 / actual_h)))
        
        if game_state == G_STATE_MENU:
            for idx, r in enumerate(menu_rects):
                if r.collidepoint(virtual_mouse_pos):
                    if main_menu_idx != idx:
                        main_menu_idx = idx
                        audio.play_sound("block")
                        
        elif game_state == G_STATE_PAUSED:
            for idx, r in enumerate(pause_rects):
                if r.collidepoint(virtual_mouse_pos):
                    if pause_menu_idx != idx:
                        pause_menu_idx = idx
                        audio.play_sound("block")
                        
        elif game_state == G_STATE_SETTINGS:
            for idx, r in enumerate(settings_rects):
                if r.collidepoint(virtual_mouse_pos):
                    if settings_menu_idx != idx:
                        settings_menu_idx = idx
                        audio.play_sound("block")
                        
        elif game_state == G_STATE_CHAR_SELECT:
            for idx, r in enumerate(char_select_rects):
                if r.collidepoint(virtual_mouse_pos):
                    if not p1_chosen:
                        if p1_char_idx != idx:
                            p1_char_idx = idx
                            audio.play_sound("block")
                    elif not p2_chosen:
                        if p2_char_idx != idx:
                            p2_char_idx = idx
                            audio.play_sound("block")
        
        # --- EVENT PROCESSING ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left Click
                    # Map physical click coords back to virtual coordinate spaces
                    cx, cy = event.pos
                    click_pos = (int(cx * (1280.0 / actual_w)), int(cy * (720.0 / actual_h)))
                    
                    if game_state == G_STATE_MENU:
                        for idx, r in enumerate(menu_rects):
                            if r.collidepoint(click_pos):
                                main_menu_idx = idx
                                audio.play_sound("win")
                                if main_menu_idx == 0: # PvP
                                    is_ai_mode = False
                                    is_training_mode = False
                                    p1_chosen = False
                                    p2_chosen = False
                                    p1_char_idx = 0
                                    p2_char_idx = 1
                                    game_state = G_STATE_CHAR_SELECT
                                elif main_menu_idx == 1: # PvAI
                                    is_ai_mode = True
                                    is_training_mode = False
                                    p1_chosen = False
                                    p2_chosen = False
                                    p1_char_idx = 0
                                    p2_char_idx = 1
                                    game_state = G_STATE_CHAR_SELECT
                                elif main_menu_idx == 2: # Training
                                    is_ai_mode = False
                                    is_training_mode = True
                                    p1_chosen = False
                                    p2_chosen = False
                                    p1_char_idx = 0
                                    p2_char_idx = 1
                                    game_state = G_STATE_CHAR_SELECT
                                elif main_menu_idx == 3: # Settings
                                    settings_prev_state = G_STATE_MENU
                                    settings_menu_idx = 0
                                    game_state = G_STATE_SETTINGS
                                elif main_menu_idx == 4: # Exit
                                    running = False
                                break
                                
                    elif game_state == G_STATE_CHAR_SELECT:
                        for idx, r in enumerate(char_select_rects):
                            if r.collidepoint(click_pos):
                                if not p1_chosen:
                                    p1_char_idx = idx
                                    p1_chosen = True
                                    audio.play_sound("win")
                                elif not p2_chosen:
                                    p2_char_idx = idx
                                    p2_chosen = True
                                    audio.play_sound("win")
                                    
                                    # Both chosen! Load configurations and start the combat
                                    p1.char_type = CHAR_COMPILER if p1_char_idx == 0 else CHAR_SCRIPT_KIDDIE
                                    p2.char_type = CHAR_COMPILER if p2_char_idx == 0 else CHAR_SCRIPT_KIDDIE
                                    p1.reset(p1_spawn_x, spawn_y, True)
                                    p2.reset(p2_spawn_x, spawn_y, False)
                                    p1_combo = 0
                                    p2_combo = 0
                                    match_timer = 99.0
                                    match_state = STATE_INTRO
                                    intro_start_time = current_time
                                    win_sound_played = False
                                    winner_name = ""
                                    particles.clear()
                                    ui.reset()
                                    game_state = G_STATE_PLAYING
                                break
                                
                    elif game_state == G_STATE_PAUSED:
                        for idx, r in enumerate(pause_rects):
                            if r.collidepoint(click_pos):
                                pause_menu_idx = idx
                                audio.play_sound("win")
                                if is_game_over_pause:
                                    # Game Over items: ["RETRY", "SETTINGS", "MAIN MENU", "EXIT"]
                                    if pause_menu_idx == 0: # RETRY
                                        p1.reset(p1_spawn_x, spawn_y, True)
                                        p2.reset(p2_spawn_x, spawn_y, False)
                                        p1_combo = 0
                                        p2_combo = 0
                                        match_timer = 99.0
                                        match_state = STATE_INTRO
                                        intro_start_time = current_time
                                        win_sound_played = False
                                        winner_name = ""
                                        particles.clear()
                                        ui.reset()
                                        audio.stop_all()
                                        audio.play_bgm()
                                        is_game_over_pause = False
                                        game_state = G_STATE_PLAYING
                                    elif pause_menu_idx == 1: # SETTINGS
                                        settings_prev_state = G_STATE_PAUSED
                                        settings_menu_idx = 0
                                        game_state = G_STATE_SETTINGS
                                    elif pause_menu_idx == 2: # MAIN MENU
                                        audio.stop_all()
                                        audio.play_bgm()
                                        game_state = G_STATE_MENU
                                    elif pause_menu_idx == 3: # EXIT
                                        running = False
                                else:
                                    # Pause items: ["CONTINUE", "RESTART", "SETTINGS", "MAIN MENU", "EXIT"]
                                    if pause_menu_idx == 0: # Continue
                                        paused_duration = current_time - pause_start_time
                                        if match_state == STATE_INTRO:
                                            intro_start_time += paused_duration
                                        elif match_state == STATE_FIGHT:
                                            timer_start_time += paused_duration
                                        audio.set_music_volume(audio.music_volume) # restore volume
                                        game_state = G_STATE_PLAYING
                                    elif pause_menu_idx == 1: # Restart
                                        p1.reset(p1_spawn_x, spawn_y, True)
                                        p2.reset(p2_spawn_x, spawn_y, False)
                                        p1_combo = 0
                                        p2_combo = 0
                                        match_timer = 99.0
                                        match_state = STATE_INTRO
                                        intro_start_time = current_time
                                        win_sound_played = False
                                        winner_name = ""
                                        particles.clear()
                                        ui.reset()
                                        audio.stop_all()
                                        audio.play_bgm()
                                        game_state = G_STATE_PLAYING
                                    elif pause_menu_idx == 2: # Settings
                                        settings_prev_state = G_STATE_PAUSED
                                        settings_menu_idx = 0
                                        game_state = G_STATE_SETTINGS
                                    elif pause_menu_idx == 3: # Return to Main Menu
                                        audio.stop_all()
                                        audio.play_bgm()
                                        game_state = G_STATE_MENU
                                    elif pause_menu_idx == 4: # Exit Game
                                        running = False
                                break
                                
                    elif game_state == G_STATE_SETTINGS:
                        # Click BGM volume arrows
                        if mus_l_rect.collidepoint(click_pos):
                            audio.set_music_volume(audio.music_volume - 0.05)
                            audio.play_sound("block")
                        elif mus_r_rect.collidepoint(click_pos):
                            audio.set_music_volume(audio.music_volume + 0.05)
                            audio.play_sound("block")
                        # Click SFX volume arrows
                        elif sfx_l_rect.collidepoint(click_pos):
                            audio.set_sfx_volume(audio.sfx_volume - 0.05)
                            audio.play_sound("block")
                        elif sfx_r_rect.collidepoint(click_pos):
                            audio.set_sfx_volume(audio.sfx_volume + 0.05)
                            audio.play_sound("block")
                        # Click Resolution arrows
                        elif res_l_rect.collidepoint(click_pos):
                            if not is_fullscreen:
                                res_idx = (res_idx - 1) % len(resolutions)
                                screen = apply_video_settings()
                                audio.play_sound("block")
                        elif res_r_rect.collidepoint(click_pos):
                            if not is_fullscreen:
                                res_idx = (res_idx + 1) % len(resolutions)
                                screen = apply_video_settings()
                                audio.play_sound("block")
                        # Click Display Mode arrows (auto adapts desktop resolution in fullscreen)
                        elif mode_l_rect.collidepoint(click_pos) or mode_r_rect.collidepoint(click_pos):
                            is_fullscreen = not is_fullscreen
                            screen = apply_video_settings()
                            audio.play_sound("block")
                        else:
                            # Click main rows (e.g. Back button)
                            for idx, r in enumerate(settings_rects):
                                if r.collidepoint(click_pos):
                                    if idx == 4: # Confirm & Return
                                        audio.play_sound("win")
                                        game_state = settings_prev_state
                                    break
                
            elif event.type == pygame.KEYDOWN:
                # ----------------- MAIN MENU SCREEN EVENTS -----------------
                if game_state == G_STATE_MENU:
                    if event.key == pygame.K_UP:
                        audio.play_sound("block") # menu tick sound
                        main_menu_idx = (main_menu_idx - 1) % len(main_menu_items)
                    elif event.key == pygame.K_DOWN:
                        audio.play_sound("block")
                        main_menu_idx = (main_menu_idx + 1) % len(main_menu_items)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        audio.play_sound("win")
                        if main_menu_idx == 0: # PvP
                            is_ai_mode = False
                            is_training_mode = False
                            p1_chosen = False
                            p2_chosen = False
                            p1_char_idx = 0
                            p2_char_idx = 1
                            game_state = G_STATE_CHAR_SELECT
                        elif main_menu_idx == 1: # PvAI
                            is_ai_mode = True
                            is_training_mode = False
                            p1_chosen = False
                            p2_chosen = False
                            p1_char_idx = 0
                            p2_char_idx = 1
                            game_state = G_STATE_CHAR_SELECT
                        elif main_menu_idx == 2: # Training
                            is_ai_mode = False
                            is_training_mode = True
                            p1_chosen = False
                            p2_chosen = False
                            p1_char_idx = 0
                            p2_char_idx = 1
                            game_state = G_STATE_CHAR_SELECT
                        elif main_menu_idx == 3: # Settings
                            settings_prev_state = G_STATE_MENU
                            settings_menu_idx = 0
                            game_state = G_STATE_SETTINGS
                        elif main_menu_idx == 4: # Exit
                            running = False
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                
                # ----------------- CHARACTER SELECT SCREEN EVENTS -----------------
                elif game_state == G_STATE_CHAR_SELECT:
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        audio.play_sound("block")
                        if not p1_chosen:
                            p1_char_idx = (p1_char_idx - 1) % 2
                        elif not p2_chosen:
                            p2_char_idx = (p2_char_idx - 1) % 2
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        audio.play_sound("block")
                        if not p1_chosen:
                            p1_char_idx = (p1_char_idx + 1) % 2
                        elif not p2_chosen:
                            p2_char_idx = (p2_char_idx + 1) % 2
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j, pygame.K_u):
                        audio.play_sound("win")
                        if not p1_chosen:
                            p1_chosen = True
                        elif not p2_chosen:
                            p2_chosen = True
                            
                            # Both chosen! Load configurations and start combat
                            p1.char_type = CHAR_COMPILER if p1_char_idx == 0 else CHAR_SCRIPT_KIDDIE
                            p2.char_type = CHAR_COMPILER if p2_char_idx == 0 else CHAR_SCRIPT_KIDDIE
                            p1.reset(p1_spawn_x, spawn_y, True)
                            p2.reset(p2_spawn_x, spawn_y, False)
                            p1_combo = 0
                            p2_combo = 0
                            match_timer = 99.0
                            match_state = STATE_INTRO
                            intro_start_time = current_time
                            win_sound_played = False
                            winner_name = ""
                            particles.clear()
                            ui.reset()
                            game_state = G_STATE_PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        audio.play_sound("block")
                        game_state = G_STATE_MENU
                
                # ----------------- SETTINGS SCREEN EVENTS -----------------
                elif game_state == G_STATE_SETTINGS:
                    if event.key == pygame.K_UP:
                        audio.play_sound("block")
                        settings_menu_idx = (settings_menu_idx - 1) % len(settings_menu_items)
                    elif event.key == pygame.K_DOWN:
                        audio.play_sound("block")
                        settings_menu_idx = (settings_menu_idx + 1) % len(settings_menu_items)
                    elif event.key == pygame.K_LEFT:
                        if settings_menu_idx == 0: # BGM
                            audio.set_music_volume(audio.music_volume - 0.05)
                        elif settings_menu_idx == 1: # SFX
                            audio.set_sfx_volume(audio.sfx_volume - 0.05)
                            audio.play_sound("block")
                        elif settings_menu_idx == 2: # Resolution (only if not fullscreen)
                            if not is_fullscreen:
                                res_idx = (res_idx - 1) % len(resolutions)
                                screen = apply_video_settings()
                                audio.play_sound("block")
                        elif settings_menu_idx == 3: # Display Mode (auto adapts desktop resolution in fullscreen)
                            is_fullscreen = not is_fullscreen
                            screen = apply_video_settings()
                            audio.play_sound("block")
                    elif event.key == pygame.K_RIGHT:
                        if settings_menu_idx == 0: # BGM
                            audio.set_music_volume(audio.music_volume + 0.05)
                        elif settings_menu_idx == 1: # SFX
                            audio.set_sfx_volume(audio.sfx_volume + 0.05)
                            audio.play_sound("block")
                        elif settings_menu_idx == 2: # Resolution (only if not fullscreen)
                            if not is_fullscreen:
                                res_idx = (res_idx + 1) % len(resolutions)
                                screen = apply_video_settings()
                                audio.play_sound("block")
                        elif settings_menu_idx == 3: # Display Mode (auto adapts desktop resolution in fullscreen)
                            is_fullscreen = not is_fullscreen
                            screen = apply_video_settings()
                            audio.play_sound("block")
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        audio.play_sound("win")
                        if settings_menu_idx == 4 or event.key == pygame.K_RETURN:
                            game_state = settings_prev_state
                    elif event.key == pygame.K_ESCAPE:
                        audio.play_sound("win")
                        game_state = settings_prev_state

                # ----------------- PAUSE OVERLAY EVENTS -----------------
                elif game_state == G_STATE_PAUSED:
                    active_items = game_over_menu_items if is_game_over_pause else pause_menu_items
                    if event.key == pygame.K_UP:
                        audio.play_sound("block")
                        pause_menu_idx = (pause_menu_idx - 1) % len(active_items)
                    elif event.key == pygame.K_DOWN:
                        audio.play_sound("block")
                        pause_menu_idx = (pause_menu_idx + 1) % len(active_items)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        audio.play_sound("win")
                        if is_game_over_pause:
                            # Game Over items: ["RETRY", "SETTINGS", "MAIN MENU", "EXIT"]
                            if pause_menu_idx == 0: # RETRY
                                p1.reset(p1_spawn_x, spawn_y, True)
                                p2.reset(p2_spawn_x, spawn_y, False)
                                p1_combo = 0
                                p2_combo = 0
                                match_timer = 99.0
                                match_state = STATE_INTRO
                                intro_start_time = current_time
                                win_sound_played = False
                                winner_name = ""
                                particles.clear()
                                ui.reset()
                                audio.stop_all()
                                audio.play_bgm()
                                is_game_over_pause = False
                                game_state = G_STATE_PLAYING
                            elif pause_menu_idx == 1: # SETTINGS
                                settings_prev_state = G_STATE_PAUSED
                                settings_menu_idx = 0
                                game_state = G_STATE_SETTINGS
                            elif pause_menu_idx == 2: # MAIN MENU
                                audio.stop_all()
                                audio.play_bgm()
                                game_state = G_STATE_MENU
                            elif pause_menu_idx == 3: # EXIT
                                running = False
                        else:
                            # Pause items: ["CONTINUE", "RESTART", "SETTINGS", "MAIN MENU", "EXIT"]
                            if pause_menu_idx == 0: # Continue
                                paused_duration = current_time - pause_start_time
                                if match_state == STATE_INTRO:
                                    intro_start_time += paused_duration
                                elif match_state == STATE_FIGHT:
                                    timer_start_time += paused_duration
                                audio.set_music_volume(audio.music_volume) # restore volume
                                game_state = G_STATE_PLAYING
                            elif pause_menu_idx == 1: # Restart
                                p1.reset(p1_spawn_x, spawn_y, True)
                                p2.reset(p2_spawn_x, spawn_y, False)
                                p1_combo = 0
                                p2_combo = 0
                                match_timer = 99.0
                                match_state = STATE_INTRO
                                intro_start_time = current_time
                                win_sound_played = False
                                winner_name = ""
                                particles.clear()
                                ui.reset()
                                audio.stop_all()
                                audio.play_bgm()
                                game_state = G_STATE_PLAYING
                            elif pause_menu_idx == 2: # Settings
                                settings_prev_state = G_STATE_PAUSED
                                settings_menu_idx = 0
                                game_state = G_STATE_SETTINGS
                            elif pause_menu_idx == 3: # Return to Main Menu
                                audio.stop_all()
                                audio.play_bgm()
                                game_state = G_STATE_MENU
                            elif pause_menu_idx == 4: # Exit Game
                                running = False
                    elif event.key == pygame.K_ESCAPE:
                        if not is_game_over_pause:
                            audio.play_sound("win")
                            # Resume game (continue)
                            paused_duration = current_time - pause_start_time
                            if match_state == STATE_INTRO:
                                intro_start_time += paused_duration
                            elif match_state == STATE_FIGHT:
                                timer_start_time += paused_duration
                            audio.set_music_volume(audio.music_volume)
                            game_state = G_STATE_PLAYING
                            
                # ----------------- ACTIVE BATTLE SCREEN EVENTS -----------------
                elif game_state == G_STATE_PLAYING:
                    # Escape pauses game
                    if event.key == pygame.K_ESCAPE:
                        if match_state == STATE_ROUND_OVER:
                            pause_start_time = current_time
                            pygame.mixer.music.set_volume(audio.music_volume * 0.25)
                            game_state = G_STATE_PAUSED
                            pause_menu_idx = 0
                            is_game_over_pause = True
                        else:
                            pause_start_time = current_time
                            # Dampen music volume while paused
                            pygame.mixer.music.set_volume(audio.music_volume * 0.25)
                            game_state = G_STATE_PAUSED
                            pause_menu_idx = 0
                            is_game_over_pause = False

        # --- STATE MACHINE UPDATES ---
        if game_state == G_STATE_PLAYING:
            keys = pygame.key.get_pressed()
            
            # 1. Match Intro state
            if match_state == STATE_INTRO:
                p1.vx = 0
                p1.update_physics()
                p1.update_animation()
                
                p2.vx = 0
                p2.update_physics()
                p2.update_animation()
                
                # Check intro countdown expiration
                elapsed_intro = current_time - intro_start_time
                if elapsed_intro >= 2500: # 2.5s intro
                    match_state = STATE_FIGHT
                    timer_start_time = current_time
                    
            # 2. Main Active Fighting state
            elif match_state == STATE_FIGHT:
                # Update Timer (frozen in Training Mode)
                if is_training_mode:
                    match_timer = 99.0
                else:
                    elapsed_play = (current_time - timer_start_time) / 1000.0
                    match_timer = max(0.0, 99.0 - elapsed_play)
                
                # Match timeout check
                if match_timer <= 0:
                    match_state = STATE_ROUND_OVER
                    if p1.hp > p2.hp:
                        winner_name = f"{p1.char_type} (P1)"
                        winner_color = COLOR_CYAN
                    elif p2.hp > p1.hp:
                        winner_name = f"{p2.char_type} (P2)"
                        winner_color = COLOR_PINK
                    else:
                        winner_name = "DRAW / STACK UNDERFLOW"
                        winner_color = COLOR_GOLD
                
                # Update players
                p1.handle_input(keys)
                
                if is_ai_mode:
                    # Update CPU AI decisions
                    update_cpu_ai(p2, p1, current_time)
                elif is_training_mode:
                    # Dummy remains stationary in training mode, but applies physics (gravity)
                    p2.vx = 0
                else:
                    # PVP (Manual controls for Player 2)
                    p2.handle_input(keys)
                    
                p1.update(p2)
                p2.update(p1)
                
                # Slowly regenerate health in Sandbox Training Mode
                if is_training_mode:
                    if p1.hp < HEALTH_MAX:
                        p1.hp = min(HEALTH_MAX, p1.hp + 0.25)
                    if p2.hp < HEALTH_MAX:
                        p2.hp = min(HEALTH_MAX, p2.hp + 0.25)
                
                # Reset combo streaks after inactivity
                if p1_combo > 0 and current_time - p1_combo_timer > 1500:
                    p1_combo = 0
                if p2_combo > 0 and current_time - p2_combo_timer > 1500:
                    p2_combo = 0
                    
                # Hitbox vs Hurtbox Collisions
                # P1 attacks P2
                p1_hitbox = p1.get_hitbox()
                if p1_hitbox and not p1.has_hit_this_attack:
                    p2_hurtbox = p2.get_hurtbox()
                    if p1_hitbox.colliderect(p2_hurtbox):
                        is_heavy = p1.state == STATE_ATTACK_HEAVY
                        # If opponent is crouching, they dodge heavy attacks!
                        if is_heavy and p2.state == STATE_CROUCH:
                            pass
                        else:
                            damage = HEAVY_DAMAGE if is_heavy else LIGHT_DAMAGE
                            p2.take_damage(damage, is_heavy, p1.facing_right)
                            p1.has_hit_this_attack = True
                            
                            if p2.state != STATE_BLOCK:
                                p1_combo += 1
                                p1_combo_timer = current_time
                                p2_combo = 0
                                
                # P2 attacks P1 (Only active if not in training sandbox mode dummy)
                p2_hitbox = p2.get_hitbox()
                if p2_hitbox and not p2.has_hit_this_attack:
                    p1_hurtbox = p1.get_hurtbox()
                    if p2_hitbox.colliderect(p1_hurtbox):
                        is_heavy = p2.state == STATE_ATTACK_HEAVY
                        # If opponent is crouching, they dodge heavy attacks!
                        if is_heavy and p1.state == STATE_CROUCH:
                            pass
                        else:
                            damage = HEAVY_DAMAGE if is_heavy else LIGHT_DAMAGE
                            p1.take_damage(damage, is_heavy, p2.facing_right)
                            p2.has_hit_this_attack = True
                            
                            if p1.state != STATE_BLOCK:
                                p2_combo += 1
                                p2_combo_timer = current_time
                                p1_combo = 0
                                
                # Projectiles vs Opponent Hurtbox Collisions
                # P1 Projectiles vs P2
                for proj in p1.projectiles[:]:
                    if proj.rect.colliderect(p2.get_hurtbox()):
                        # Crouch dodges shuriken projectiles!
                        if p2.state == STATE_CROUCH:
                            pass
                        else:
                            p2.take_damage(PROJECTILE_DAMAGE, False, p1.facing_right)
                            try:
                                p1.projectiles.remove(proj)
                            except ValueError:
                                pass
                            if p2.state != STATE_BLOCK:
                                p1_combo += 1
                                p1_combo_timer = current_time
                                p2_combo = 0
                    elif proj.x < -50 or proj.x > SCREEN_WIDTH + 50:
                        try:
                            p1.projectiles.remove(proj)
                        except ValueError:
                            pass
                            
                # P2 Projectiles vs P1
                for proj in p2.projectiles[:]:
                    if proj.rect.colliderect(p1.get_hurtbox()):
                        # Crouch dodges shuriken projectiles!
                        if p1.state == STATE_CROUCH:
                            pass
                        else:
                            p1.take_damage(PROJECTILE_DAMAGE, False, p2.facing_right)
                            try:
                                p2.projectiles.remove(proj)
                            except ValueError:
                                pass
                            if p1.state != STATE_BLOCK:
                                p2_combo += 1
                                p2_combo_timer = current_time
                                p1_combo = 0
                    elif proj.x < -50 or proj.x > SCREEN_WIDTH + 50:
                        try:
                            p2.projectiles.remove(proj)
                        except ValueError:
                            pass
                            
                # Check for death/knockouts
                if p1.state == STATE_DEAD:
                    match_state = STATE_ROUND_OVER
                    winner_name = f"{p2.char_type} (P2)"
                    winner_color = COLOR_PINK
                elif p2.state == STATE_DEAD:
                    match_state = STATE_ROUND_OVER
                    winner_name = f"{p1.char_type} (P1)"
                    winner_color = COLOR_CYAN
                    
            # 3. Match Round Over state
            elif match_state == STATE_ROUND_OVER:
                p1.update_physics()
                p1.update_animation()
                p2.update_physics()
                p2.update_animation()
                
                # Update any remaining projectiles in round over
                for proj in p1.projectiles:
                    proj.update()
                for proj in p2.projectiles:
                    proj.update()
                
                if not win_sound_played:
                    audio.stop_bgm()
                    audio.play_sound("win")
                    win_sound_played = True
                    round_over_start_time = current_time
                    
                # Auto-transition to Game Over pause menu after 2.5 seconds (2500ms)
                if current_time - round_over_start_time >= 2500:
                    pause_start_time = current_time
                    pygame.mixer.music.set_volume(audio.music_volume * 0.25)
                    game_state = G_STATE_PAUSED
                    pause_menu_idx = 0
                    is_game_over_pause = True

        # --- GRAPHICS & RENDERING PIPELINE ---
        # Draw parallax background first on virtual canvas
        stage.draw_background(canvas)
        
        # Render battle details if active/paused
        if game_state in (G_STATE_PLAYING, G_STATE_PAUSED):
            particles.draw(canvas, stage.shake_x, stage.shake_y)
            p1.draw(canvas, stage.shake_x, stage.shake_y)
            p2.draw(canvas, stage.shake_x, stage.shake_y)
            stage.draw_foreground(canvas)
            ui.draw_hud(canvas, p1, p2, match_timer)
            ui.draw_combo(canvas, p1_combo, p2_combo, p1_combo_timer, p2_combo_timer)
            ui.draw_instructions(canvas)
            
            # Announcements
            if match_state == STATE_INTRO:
                elapsed_intro = current_time - intro_start_time
                if elapsed_intro < 1400:
                    ui.draw_announcement(canvas, "ROUND 1", COLOR_CYAN)
                else:
                    ui.draw_announcement(canvas, "FIGHT!", COLOR_PINK)
            elif match_state == STATE_ROUND_OVER:
                ui.draw_game_over(canvas, winner_name, winner_color)
                
            # Pause overlay
            if game_state == G_STATE_PAUSED:
                active_items = game_over_menu_items if is_game_over_pause else pause_menu_items
                pause_rects = ui.draw_pause_menu(canvas, pause_menu_idx, active_items)
                
        # Render main menus
        elif game_state == G_STATE_MENU:
            stage.draw_foreground(canvas)
            menu_rects = ui.draw_main_menu(canvas, main_menu_idx, main_menu_items)
            
        elif game_state == G_STATE_SETTINGS:
            stage.draw_foreground(canvas)
            settings_rects, mus_l_rect, mus_r_rect, sfx_l_rect, sfx_r_rect, res_l_rect, res_r_rect, mode_l_rect, mode_r_rect = ui.draw_settings_menu(
                canvas, settings_menu_idx, settings_menu_items, audio.music_volume, audio.sfx_volume,
                resolutions[res_idx][0], resolutions[res_idx][1], is_fullscreen, virtual_mouse_pos
            )
            
        elif game_state == G_STATE_CHAR_SELECT:
            stage.draw_foreground(canvas)
            char_select_rects = ui.draw_char_select(
                canvas, p1_char_idx, p2_char_idx, p1_chosen, p2_chosen, is_ai_mode, is_training_mode,
                p1.animations[STATE_IDLE][0], p2.animations[STATE_IDLE][0], virtual_mouse_pos
            )

        # Update general visual systems
        if game_state == G_STATE_PLAYING:
            stage.update()
            particles.update()
            
        ui.update(p1, p2)
        
        # Scale the virtual 1280x720 canvas to fit the physical screen surface
        scaled_canvas = pygame.transform.smoothscale(canvas, (actual_w, actual_h))
        screen.blit(scaled_canvas, (0, 0))
        
        # Display rendering buffer
        pygame.display.flip()
        
        # Limit frame rate
        clock.tick(FPS)

    # Cleanup and exit
    audio.stop_all()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
