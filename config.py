import pygame

# Screen Dimensions
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# Floor Height
FLOOR_Y = 560

# Physics Parameters
GRAVITY = 0.8
JUMP_FORCE = -19
MOVE_SPEED = 6

# Combat Parameters
HEALTH_MAX = 100
LIGHT_DAMAGE = 8
HEAVY_DAMAGE = 18
PROJECTILE_DAMAGE = 10
LIGHT_COOLDOWN = 200  # ms
HEAVY_COOLDOWN = 500  # ms
HIT_STUN = 250        # ms

# Character Types
CHAR_COMPILER = "COMPILER"
CHAR_SCRIPT_KIDDIE = "SCRIPT_KIDDIE"

# Colors (Cyberpunk / Modern Neon Palette)
COLOR_BG = (12, 10, 24)        # Deep Space Purple/Black
COLOR_GRID = (35, 25, 65)      # Neon Purple Grid Line
COLOR_GLOW = (130, 40, 200)    # Purple Glow
COLOR_CYAN = (0, 240, 255)     # Neon Cyan (P1 / Compiler)
COLOR_PINK = (255, 0, 128)     # Neon Pink (P2 / Syntax Error)
COLOR_WHITE = (255, 255, 255)
COLOR_HEALTH_BG = (50, 20, 40) # Dark red-purple
COLOR_HEALTH_HIT = (255, 100, 100) # Intermediate damage bar color
COLOR_GOLD = (255, 215, 0)
COLOR_GREEN = (0, 255, 128)

# Fighter States
STATE_IDLE = "IDLE"
STATE_WALK = "WALK"
STATE_JUMP = "JUMP"
STATE_ATTACK_LIGHT = "ATTACK_LIGHT"
STATE_ATTACK_HEAVY = "ATTACK_HEAVY"
STATE_BLOCK = "BLOCK"
STATE_HIT = "HIT"
STATE_DEAD = "DEAD"
STATE_CROUCH = "CROUCH"

# Input Bindings
# P1 (Keyboard Left Side)
P1_KEYS = {
    "left": pygame.K_a,
    "right": pygame.K_d,
    "jump": pygame.K_w,
    "crouch": pygame.K_s,
    "light_attack": pygame.K_j,
    "heavy_attack": pygame.K_k
}

# P2 (Keyboard Right Side / Arrows + U/I)
P2_KEYS = {
    "left": pygame.K_LEFT,
    "right": pygame.K_RIGHT,
    "jump": pygame.K_UP,
    "crouch": pygame.K_DOWN,
    "light_attack": pygame.K_u,
    "heavy_attack": pygame.K_i
}
