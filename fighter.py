import pygame
import math
from config import *

class ShurikenProjectile:
    def __init__(self, x, y, facing_right, color):
        self.x = x
        self.y = y
        self.vx = 14 if facing_right else -14 # Projectile speed
        self.color = color
        self.angle = 0
        self.radius = 16
        
    def update(self):
        self.x += self.vx
        self.angle = (self.angle + 25) % 360
        
    @property
    def rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)
        
    def draw(self, surface, offset_x=0, offset_y=0):
        # Draw spinning star polygon (cyberpunk style shuriken)
        points = []
        rad_angle = math.radians(self.angle)
        px = self.x + offset_x
        py = self.y + offset_y
        for i in range(8):
            a = rad_angle + i * (math.pi / 4)
            r = self.radius if i % 2 == 0 else self.radius // 2.5
            pt_x = px + math.cos(a) * r
            pt_y = py + math.sin(a) * r
            points.append((pt_x, pt_y))
            
        pygame.draw.polygon(surface, COLOR_GLOW, points, 3)
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.circle(surface, COLOR_WHITE, (int(px), int(py)), 4)

class Fighter:
    def __init__(self, x, y, is_p1, color, spritesheet_path, controls, audio_manager, particle_manager, stage, char_type=CHAR_COMPILER):
        self.x = x
        self.y = y
        self.is_p1 = is_p1
        self.color = color
        self.controls = controls
        self.audio = audio_manager
        self.particles = particle_manager
        self.stage = stage
        self.char_type = char_type
        
        # Dimensions
        self.width = 128
        self.height = 128
        
        # Physics
        self.vx = 0
        self.vy = 0
        self.is_grounded = True
        
        # Combat Stats
        self.hp = HEALTH_MAX
        self.state = STATE_IDLE
        self.facing_right = True if is_p1 else False
        
        # Projectiles
        self.projectiles = []
        self.has_thrown_projectile = False
        
        # Animation
        self.animations = {}
        self.load_spritesheet(spritesheet_path)
        self.frame_index = 0
        self.last_frame_time = pygame.time.get_ticks()
        
        # Timing & Cooldowns
        self.attack_cooldown_timer = 0
        self.hit_stun_timer = 0
        self.has_hit_this_attack = False
        self.last_crouch_dodge_time = 0
        
        # Frame durations for states (in ms)
        self.frame_durations = {
            STATE_IDLE: 150,
            STATE_WALK: 100,
            STATE_JUMP: 120,
            STATE_ATTACK_LIGHT: 55,
            STATE_ATTACK_HEAVY: 90,
            STATE_BLOCK: 150,
            STATE_HIT: 80,
            STATE_DEAD: 150,
            STATE_CROUCH: 150
        }

    def load_spritesheet(self, path):
        """Loads and slices the 128x128 spritesheet into separate animation frames."""
        try:
            sheet = pygame.image.load(path).convert_alpha()
        except Exception as e:
            print(f"Error loading spritesheet {path}: {e}. Generating placeholder surfaces.")
            # Fallback placeholder
            sheet = pygame.Surface((512, 1024), pygame.SRCALPHA)
            
        w = self.width
        states_list = [
            STATE_IDLE,
            STATE_WALK,
            STATE_JUMP,
            STATE_ATTACK_LIGHT,
            STATE_ATTACK_HEAVY,
            STATE_BLOCK,
            STATE_HIT,
            STATE_DEAD,
            STATE_CROUCH
        ]
        
        # Slice frames: each state has a row, with 4 columns
        for row_idx, state in enumerate(states_list):
            self.animations[state] = []
            
            # Map how many unique frames each state has (same as asset_generator)
            if state == STATE_BLOCK:
                num_frames = 2
            elif state == STATE_HIT:
                num_frames = 3
            else:
                num_frames = 4
                
            for col_idx in range(4):
                # We duplicate frames where col_idx >= num_frames to keep lists equal length
                target_col = min(col_idx, num_frames - 1)
                rect = pygame.Rect(target_col * w, row_idx * w, w, w)
                frame = sheet.subsurface(rect)
                self.animations[state].append(frame)

    def get_hurtbox(self):
        """Returns the character's body hit boundary (hurtbox)."""
        # Sized smaller than 128x128 to represent character body closely
        box_w = 46
        box_h = 52 if self.state == STATE_CROUCH else 96
        # Align hurtbox near bottom-center of the 128x128 cell
        box_x = self.x + (self.width - box_w) // 2
        box_y = self.y + (self.height - box_h) - 10
        return pygame.Rect(box_x, box_y, box_w, box_h)

    def get_hitbox(self):
        """Returns active attack hit boundary if attacking on specific frames."""
        # Attack hitbox is only active during frame 1 and 2 of attack animations
        if self.state == STATE_ATTACK_LIGHT and self.frame_index in (1, 2):
            box_w = 55
            box_h = 24
            # Placed in front of character
            if self.facing_right:
                box_x = self.x + 85
            else:
                box_x = self.x + 128 - 85 - box_w
            box_y = self.y + 48
            return pygame.Rect(box_x, box_y, box_w, box_h)
            
        elif self.state == STATE_ATTACK_HEAVY and self.frame_index in (1, 2):
            # Script Kiddie throws projectile, so has no melee heavy hitbox
            if self.char_type == CHAR_SCRIPT_KIDDIE:
                return None
            box_w = 75
            box_h = 75
            if self.facing_right:
                box_x = self.x + 85
            else:
                box_x = self.x + 128 - 85 - box_w
            box_y = self.y + 25
            return pygame.Rect(box_x, box_y, box_w, box_h)
            
        return None

    def handle_input(self, keys_pressed):
        """Handles user movement and attack inputs, updating states & velocities."""
        current_time = pygame.time.get_ticks()
        
        # 1. Lock controls if in non-interruptible states
        if self.state in (STATE_HIT, STATE_DEAD) or self.hit_stun_timer > current_time:
            return
            
        # If mid-attack, lock movement
        if self.state in (STATE_ATTACK_LIGHT, STATE_ATTACK_HEAVY):
            self.vx = 0
            return
            
        self.vx = 0
        
        # 2. Extract Key Bindings
        k_left = self.controls["left"]
        k_right = self.controls["right"]
        k_jump = self.controls["jump"]
        k_light = self.controls["light_attack"]
        k_heavy = self.controls["heavy_attack"]
        
        # 3. Determine if backing up (away from opponent) to BLOCK
        # Back-to-block mechanism: if opponent is on right and we press left, or vice-versa
        is_backing_up = False
        if self.facing_right and keys_pressed[k_left]:
            is_backing_up = True
        elif not self.facing_right and keys_pressed[k_right]:
            is_backing_up = True

        # 4. Check Attacks
        if keys_pressed[k_light] and current_time > self.attack_cooldown_timer:
            self.set_state(STATE_ATTACK_LIGHT)
            self.attack_cooldown_timer = current_time + LIGHT_COOLDOWN
            self.audio.play_sound("whoosh")
            self.has_hit_this_attack = False
            return
            
        if keys_pressed[k_heavy] and current_time > self.attack_cooldown_timer:
            self.set_state(STATE_ATTACK_HEAVY)
            self.attack_cooldown_timer = current_time + HEAVY_COOLDOWN
            self.audio.play_sound("heavy_whoosh")
            self.has_hit_this_attack = False
            self.has_thrown_projectile = False # Reset projectile throw flag
            return

        # 5. Check Crouching
        k_crouch = self.controls["crouch"]
        if keys_pressed[k_crouch] and self.is_grounded:
            self.set_state(STATE_CROUCH)
            self.vx = 0
            return

        # 6. Check Blocking
        if is_backing_up and self.is_grounded:
            self.set_state(STATE_BLOCK)
            # Retain a slow backwards retreat velocity while blocking
            retreat_dir = -1 if self.facing_right else 1
            self.vx = retreat_dir * (MOVE_SPEED * 0.3)
            return

        # 6. Check Movement (only if not blocking)
        moving = False
        if keys_pressed[k_left]:
            self.vx = -MOVE_SPEED
            moving = True
        elif keys_pressed[k_right]:
            self.vx = MOVE_SPEED
            moving = True
            
        # 7. Check Jumping
        if keys_pressed[k_jump] and self.is_grounded:
            self.vy = JUMP_FORCE
            self.is_grounded = False
            self.set_state(STATE_JUMP)
            self.audio.play_sound("jump")
            self.particles.spawn_dust(self.x + self.width // 2, FLOOR_Y)
            return
            
        # 8. Set standing states (Idle vs Walking)
        if self.is_grounded:
            if moving:
                self.set_state(STATE_WALK)
            else:
                self.set_state(STATE_IDLE)

    def reset(self, x, y, facing_right):
        """Forces a reset of the fighter's position, state, and stats for a new round."""
        self.x = x
        self.y = y
        self.hp = HEALTH_MAX
        self.state = STATE_IDLE
        self.vx = 0
        self.vy = 0
        self.is_grounded = True
        self.facing_right = facing_right
        self.frame_index = 0
        self.last_frame_time = pygame.time.get_ticks()
        self.attack_cooldown_timer = 0
        self.hit_stun_timer = 0
        self.has_hit_this_attack = False
        self.projectiles.clear()
        self.has_thrown_projectile = False
        self.last_crouch_dodge_time = 0

    def set_state(self, new_state):
        """Helper to switch states and reset animation indices properly."""
        if self.state == new_state:
            return
        if self.state == STATE_DEAD:
            return # Dead is final
            
        self.state = new_state
        self.frame_index = 0
        self.last_frame_time = pygame.time.get_ticks()

    def update_physics(self):
        """Updates gravity, horizontal displacement, and screen boundaries."""
        if self.state == STATE_DEAD:
            # Drop to the floor if dead in mid-air
            if not self.is_grounded:
                self.vy += GRAVITY
                self.y += self.vy
                if self.y >= FLOOR_Y - self.height:
                    self.y = FLOOR_Y - self.height
                    self.vy = 0
                    self.is_grounded = True
            self.vx = 0
            return

        # Apply gravity if in the air
        if not self.is_grounded:
            self.vy += GRAVITY
            
        # Move coordinates
        self.x += self.vx
        self.y += self.vy
        
        # Floor collision check
        if self.y >= FLOOR_Y - self.height:
            self.y = FLOOR_Y - self.height
            self.vy = 0
            if not self.is_grounded:
                self.is_grounded = True
                self.audio.play_sound("land")
                self.particles.spawn_dust(self.x + self.width // 2, FLOOR_Y)
                # If landing, transition back to idle or walk
                if self.state == STATE_JUMP:
                    self.set_state(STATE_IDLE)
                    
        # Screen boundary check
        if self.x < 0:
            self.x = 0
        elif self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width

    def update_animation(self):
        """Updates frame indexes using a time-delta method for stable animation."""
        current_time = pygame.time.get_ticks()
        duration = self.frame_durations.get(self.state, 100)
        
        if current_time - self.last_frame_time > duration:
            self.last_frame_time = current_time
            self.frame_index += 1
            
            # Spawn projectile on frame 1 of heavy attack for Script Kiddie
            if (self.state == STATE_ATTACK_HEAVY and self.char_type == CHAR_SCRIPT_KIDDIE 
                    and self.frame_index == 1 and not self.has_thrown_projectile):
                self.has_thrown_projectile = True
                spawn_x = self.x + 90 if self.facing_right else self.x - 10
                spawn_y = self.y + 55
                self.projectiles.append(ShurikenProjectile(spawn_x, spawn_y, self.facing_right, self.color))
            
            # Check animation loops and completions
            frames_count = len(self.animations[self.state])
            
            if self.frame_index >= frames_count:
                # 1. Non-looping state overrides
                if self.state in (STATE_ATTACK_LIGHT, STATE_ATTACK_HEAVY):
                    self.set_state(STATE_IDLE)
                elif self.state == STATE_HIT:
                    self.set_state(STATE_IDLE)
                elif self.state == STATE_DEAD:
                    # Hold on final frame of death
                    self.frame_index = frames_count - 1
                elif self.state == STATE_JUMP:
                    # In air jump frames hold on final jump position
                    self.frame_index = frames_count - 1
                else:
                    # Loop normally
                    self.frame_index = 0

    def update(self, opponent):
        """Fighter frame tick update."""
        # 1. Dynamically flip orientation based on relative position
        if self.state != STATE_DEAD and opponent.state != STATE_DEAD:
            self.facing_right = (self.x + self.width // 2) < (opponent.x + opponent.width // 2)
            
        # 2. Physics & Animations
        self.update_physics()
        self.update_animation()
        
        # 3. Update active projectiles
        for proj in self.projectiles:
            proj.update()

    def take_damage(self, amount, is_heavy, attacker_facing_right):
        """Handles incoming attacks, damage reduction during block, and knockbacks."""
        if self.state == STATE_DEAD:
            return
            
        current_time = pygame.time.get_ticks()
        
        # 1. Check if BLOCK is active
        if self.state == STATE_BLOCK:
            # Reduced damage (90% reduction, minimum 1 damage)
            damage_taken = max(1, int(amount * 0.1))
            self.hp -= damage_taken
            
            # Block effects
            self.audio.play_sound("block")
            # Spawn block spark at front
            spark_x = self.x + 85 if not attacker_facing_right else self.x + 40
            self.particles.spawn_sparks(spark_x, self.y + 60, COLOR_WHITE)
            
            # Minor knockback even when blocking
            knockback_dir = 1 if attacker_facing_right else -1
            self.x += knockback_dir * 12
            print(f"Blocked! Took {damage_taken} damage.")
        
        # 2. Taken clean hit
        else:
            self.hp -= amount
            if self.hp <= 0:
                self.hp = 0
                self.set_state(STATE_DEAD)
                self.audio.play_sound("death")
            else:
                self.set_state(STATE_HIT)
                self.hit_stun_timer = current_time + HIT_STUN
                self.audio.play_sound("hit")
                
            # Sparks VFX and floating error text
            spark_x = self.x + 64
            spark_y = self.y + 64
            self.particles.spawn_sparks(spark_x, spark_y, self.color)
            self.particles.spawn_hit_text(spark_x, spark_y, is_heavy, self.color)
            
            # Shake camera
            shake_amp = 14 if is_heavy else 6
            shake_dur = 250 if is_heavy else 120
            self.stage.trigger_shake(shake_dur, shake_amp)
            
            # Physics Knockback
            knockback_vel = 12 if is_heavy else 6
            knockback_dir = 1 if attacker_facing_right else -1
            self.vx = knockback_dir * knockback_vel
            if not self.is_grounded:
                self.vy = -4 # Pop up slightly in air hits
                
            print(f"Hit! Took {amount} damage. HP left: {self.hp}")

    def draw(self, surface, offset_x=0, offset_y=0):
        """Draws current animation frame, flipped according to orientation."""
        try:
            frames = self.animations[self.state]
            frame = frames[self.frame_index]
        except (KeyError, IndexError):
            # Error fallback
            frame = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.rect(frame, self.color, (0, 0, self.width, self.height), 2)
            
        # Flip image if looking left (spritesheets face right by default)
        if not self.facing_right:
            frame = pygame.transform.flip(frame, True, False)
            
        px = int(self.x + offset_x)
        py = int(self.y + offset_y)
        surface.blit(frame, (px, py))
        
        # Draw projectiles
        for proj in self.projectiles:
            proj.draw(surface, offset_x, offset_y)
