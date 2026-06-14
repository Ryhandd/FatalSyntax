import pygame
import random
import math
from config import *

class Particle:
    def __init__(self, x, y, dx, dy, color, size, life, shape="circle", text=None):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.color = color
        self.size = size
        self.max_life = life
        self.life = life
        self.shape = shape
        self.text = text
        self.gravity = 0.12 if shape == "spark" else 0.0
        
        # Initialize font if it's a text particle
        if self.text:
            self.font = pygame.font.SysFont("Courier New", 13, bold=True)

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.dy += self.gravity
        self.life -= 1

    def draw(self, surface, offset_x=0, offset_y=0):
        if self.life <= 0:
            return
            
        alpha = int((self.life / self.max_life) * 255)
        px = int(self.x + offset_x)
        py = int(self.y + offset_y)
        
        # 1. Text particles
        if self.text:
            text_surf = self.font.render(self.text, True, self.color)
            # Create transparent surface to fade out text
            text_fade = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
            text_fade.fill((255, 255, 255, alpha))
            # Blit original text with alpha channel overlay
            text_surf.blit(text_fade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            surface.blit(text_surf, (px - text_surf.get_width()//2, py - text_surf.get_height()//2))
            return
            
        # 2. Vector/Drawing particles
        radius = int(self.size * (self.life / self.max_life))
        if radius < 1:
            radius = 1
            
        # Draw glowing sparks/shapes
        if self.shape == "spark":
            # Glow effect
            glow_surf = pygame.Surface((radius * 6, radius * 6), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (self.color[0], self.color[1], self.color[2], alpha // 5), (radius * 3, radius * 3), radius * 3)
            pygame.draw.circle(glow_surf, (self.color[0], self.color[1], self.color[2], alpha), (radius * 3, radius * 3), radius)
            surface.blit(glow_surf, (px - radius * 3, py - radius * 3))
        else:
            # Dust / expansion smoke
            glow_surf = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (self.color[0], self.color[1], self.color[2], alpha // 4), (radius * 2, radius * 2), radius * 2)
            surface.blit(glow_surf, (px - radius * 2, py - radius * 2))

class ParticleManager:
    def __init__(self):
        self.particles = []
        
    def add_particle(self, particle):
        self.particles.append(particle)
        
    def spawn_sparks(self, x, y, color):
        """Spawns spark explosion when hit lands."""
        for _ in range(12):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2.0, 5.5)
            dx = math.cos(angle) * speed
            dy = math.sin(angle) * speed - random.uniform(1.5, 3.5) # upward bias
            life = random.randint(12, 25)
            size = random.randint(3, 5)
            self.add_particle(Particle(x, y, dx, dy, color, size, life, shape="spark"))
            
    def spawn_dust(self, x, y):
        """Spawns soft dust cloud on jumping or landing."""
        for _ in range(6):
            dx = random.uniform(-1.2, 1.2)
            dy = random.uniform(-0.4, 0.0)
            life = random.randint(18, 30)
            size = random.randint(5, 8)
            # Soft purple-gray dust
            self.add_particle(Particle(x, y, dx, dy, (120, 100, 160), size, life, shape="dust"))
            
    def spawn_hit_text(self, x, y, is_heavy, color):
        """Spawns glowing floating programming error/warning text."""
        texts_light = ["BUG", "WARN", "0x00", "ERR", "TRY", "!=", "[]", "{}"]
        texts_heavy = ["SYNTAX ERROR", "NULL POINTER", "FATAL EXCEPTION", "COMPILER CRASH", "STACK OVERFLOW", "OUT OF MEMORY"]
        txt = random.choice(texts_heavy if is_heavy else texts_light)
        
        # Float up and slide slightly
        dx = random.uniform(-0.4, 0.4)
        dy = -1.8
        life = 40
        self.add_particle(Particle(x, y - 25, dx, dy, color, 12, life, text=txt))
        
    def update(self):
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]
        
    def draw(self, surface, offset_x=0, offset_y=0):
        for p in self.particles:
            p.draw(surface, offset_x, offset_y)
            
    def clear(self):
        self.particles.clear()
