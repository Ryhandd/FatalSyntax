import os
import pygame
import random
from config import *

class Stage:
    def __init__(self):
        # Load background image
        bg_path = os.path.join("assets", "images", "background.png")
        if os.path.exists(bg_path):
            self.bg_image = pygame.image.load(bg_path).convert()
        else:
            # Fallback black screen if background image fails to load
            self.bg_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.bg_image.fill(COLOR_BG)
            
        self.floor_y = FLOOR_Y
        
        # Screen shake parameters
        self.shake_duration = 0
        self.shake_amplitude = 0
        self.shake_x = 0
        self.shake_y = 0
        
        # Parallax code rain columns in the background
        self.code_columns = []
        for _ in range(16):
            x = random.randint(30, SCREEN_WIDTH - 60)
            y = random.randint(-400, 0)
            speed = random.uniform(1.2, 3.5)
            length = random.randint(6, 14)
            # Store column parameters
            self.code_columns.append({
                "x": x,
                "y": y,
                "speed": speed,
                "length": length,
                "is_p1_theme": random.choice([True, False])
            })
            
        self.font = pygame.font.SysFont("Courier New", 12, bold=True)

    def trigger_shake(self, duration_ms, amplitude):
        """Triggers screen shake with a specific duration (ms) and max offset amplitude."""
        # Calculate duration in frames based on 60 FPS
        self.shake_duration = max(self.shake_duration, int(duration_ms * FPS / 1000))
        self.shake_amplitude = max(self.shake_amplitude, amplitude)

    def update(self):
        """Updates screen shake decay and updates parallax background elements."""
        # 1. Update Screen Shake
        if self.shake_duration > 0:
            # Shake offset values decay over time
            decay_factor = self.shake_duration / (self.shake_duration + 5)
            current_amplitude = int(self.shake_amplitude * decay_factor)
            
            if current_amplitude > 0:
                self.shake_x = random.randint(-current_amplitude, current_amplitude)
                self.shake_y = random.randint(-current_amplitude, current_amplitude)
            else:
                self.shake_x = 0
                self.shake_y = 0
                
            self.shake_duration -= 1
            if self.shake_duration == 0:
                self.shake_amplitude = 0
                self.shake_x = 0
                self.shake_y = 0
        else:
            self.shake_x = 0
            self.shake_y = 0
            
        # 2. Update Code rain scrolling
        for col in self.code_columns:
            col["y"] += col["speed"]
            # Reset code column when it drops below screen floor
            if col["y"] > self.floor_y - 50:
                col["y"] = random.randint(-300, -100)
                col["x"] = random.randint(30, SCREEN_WIDTH - 60)
                col["speed"] = random.uniform(1.2, 3.5)
                col["length"] = random.randint(6, 14)

    def draw_background(self, surface):
        """Draws the stage background with a minor parallax offset based on screen shake."""
        # Background moves less than foreground to create depth (shake / 2)
        bg_offset_x = self.shake_x // 2
        bg_offset_y = self.shake_y // 2
        surface.blit(self.bg_image, (bg_offset_x, bg_offset_y))
        
        # Render code streams floating behind fighters
        for col in self.code_columns:
            col_x = col["x"] + bg_offset_x
            col_y = col["y"] + bg_offset_y
            
            for i in range(col["length"]):
                # Fade out top characters of the column
                alpha = int(((i + 1) / col["length"]) * 140)
                if alpha <= 0:
                    continue
                    
                # Generate binary string
                char = "1" if (i + int(pygame.time.get_ticks() / 150)) % 2 == 0 else "0"
                
                # Pick color (Cyan or Pink glow theme)
                base_color = COLOR_CYAN if col["is_p1_theme"] else COLOR_PINK
                
                char_surf = self.font.render(char, True, base_color)
                # Create alpha surface to apply transparency
                char_alpha = pygame.Surface(char_surf.get_size(), pygame.SRCALPHA)
                char_alpha.fill((255, 255, 255, alpha))
                char_surf.blit(char_alpha, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                
                surface.blit(char_surf, (col_x, col_y + i * 14))

    def draw_foreground(self, surface):
        """Draws floor grids and glowing divider lines with screen shake offset."""
        # Draw floor overlays
        floor_h = SCREEN_HEIGHT - self.floor_y
        floor_surf = pygame.Surface((SCREEN_WIDTH, floor_h), pygame.SRCALPHA)
        # Translucent grid overlay
        floor_surf.fill((16, 10, 32, 130))
        
        # Perspective floor drawing
        cx = SCREEN_WIDTH // 2
        for x in range(0, SCREEN_WIDTH + 80, 50):
            # Distort lines based on vanishing point to form depth
            dx = x - cx
            pygame.draw.line(floor_surf, (60, 45, 90, 70), (x, 0), (cx + int(dx * 1.6), floor_h), 1)
            
        # Horizontal floor lines
        for y in range(0, floor_h, 25):
            pygame.draw.line(floor_surf, (60, 45, 90, 70), (0, y), (SCREEN_WIDTH, y), 1)
            
        # Draw floor surf onto screen
        surface.blit(floor_surf, (self.shake_x, self.floor_y + self.shake_y))
        
        # Neon floor divide boundary
        pygame.draw.line(surface, COLOR_GLOW, (0, self.floor_y + self.shake_y), (SCREEN_WIDTH, self.floor_y + self.shake_y), 3)
        pygame.draw.line(surface, COLOR_WHITE, (0, self.floor_y + self.shake_y), (SCREEN_WIDTH, self.floor_y + self.shake_y), 1)
