import math
import pygame
from config import *

class UI:
    def __init__(self):
        # Initialize fonts
        self.font_name = pygame.font.SysFont("Courier New", 18, bold=True)
        self.font_timer = pygame.font.SysFont("Impact", 36)
        self.font_announcement = pygame.font.SysFont("Impact", 64)
        self.font_sub = pygame.font.SysFont("Courier New", 20, bold=True)
        self.font_combo = pygame.font.SysFont("Impact", 28)
        self.font_menu_title = pygame.font.SysFont("Impact", 84)
        self.font_menu_item = pygame.font.SysFont("Courier New", 22, bold=True)
        self.font_menu_help = pygame.font.SysFont("Courier New", 13)
        
        # Ghost health (damage buffer animation)
        self.p1_ghost_hp = HEALTH_MAX
        self.p2_ghost_hp = HEALTH_MAX

    def update(self, p1, p2):
        """Smoothens the ghost health bars catching up to actual health."""
        # P1 Ghost HP
        if self.p1_ghost_hp > p1.hp:
            self.p1_ghost_hp -= 0.45
            if self.p1_ghost_hp < p1.hp:
                self.p1_ghost_hp = p1.hp
        elif self.p1_ghost_hp < p1.hp:
            self.p1_ghost_hp = p1.hp # Instant catchup if healed/reset
            
        # P2 Ghost HP
        if self.p2_ghost_hp > p2.hp:
            self.p2_ghost_hp -= 0.45
            if self.p2_ghost_hp < p2.hp:
                self.p2_ghost_hp = p2.hp
        elif self.p2_ghost_hp < p2.hp:
            self.p2_ghost_hp = p2.hp

    def draw_hud(self, surface, p1, p2, match_time):
        """Draws health bars, player names, and timer."""
        # 1. Health Bar Dimensions
        bar_w = 420
        bar_h = 24
        p1_x = 50
        p2_x = SCREEN_WIDTH - 50 - bar_w
        bar_y = 45
        
        # --- P1 HEALTH BAR (COMPILER) ---
        # Bar background
        pygame.draw.rect(surface, COLOR_HEALTH_BG, (p1_x, bar_y, bar_w, bar_h), border_radius=4)
        # P1 Ghost health
        p1_ghost_w = int(bar_w * (self.p1_ghost_hp / HEALTH_MAX))
        if p1_ghost_w > 0:
            pygame.draw.rect(surface, COLOR_HEALTH_HIT, (p1_x, bar_y, p1_ghost_w, bar_h), border_radius=4)
        # P1 Actual health
        p1_actual_w = int(bar_w * (p1.hp / HEALTH_MAX))
        if p1_actual_w > 0:
            pygame.draw.rect(surface, COLOR_CYAN, (p1_x, bar_y, p1_actual_w, bar_h), border_radius=4)
        # Neon Border
        pygame.draw.rect(surface, COLOR_CYAN, (p1_x, bar_y, bar_w, bar_h), 2, border_radius=4)
        
        # --- P2 HEALTH BAR (SYNTAX_ERROR) ---
        # Bar background
        pygame.draw.rect(surface, COLOR_HEALTH_BG, (p2_x, bar_y, bar_w, bar_h), border_radius=4)
        # P2 Ghost health (anchored right)
        p2_ghost_w = int(bar_w * (self.p2_ghost_hp / HEALTH_MAX))
        if p2_ghost_w > 0:
            pygame.draw.rect(surface, COLOR_HEALTH_HIT, (p2_x + (bar_w - p2_ghost_w), bar_y, p2_ghost_w, bar_h), border_radius=4)
        # P2 Actual health (anchored right)
        p2_actual_w = int(bar_w * (p2.hp / HEALTH_MAX))
        if p2_actual_w > 0:
            pygame.draw.rect(surface, COLOR_PINK, (p2_x + (bar_w - p2_actual_w), bar_y, p2_actual_w, bar_h), border_radius=4)
        # Neon Border
        pygame.draw.rect(surface, COLOR_PINK, (p2_x, bar_y, bar_w, bar_h), 2, border_radius=4)
        
        # 2. Player Names
        name_p1 = self.font_name.render(f"{p1.char_type} (P1)", True, COLOR_CYAN)
        name_p2 = self.font_name.render(f"{p2.char_type} (P2)", True, COLOR_PINK)
        surface.blit(name_p1, (p1_x, bar_y - 25))
        surface.blit(name_p2, (p2_x + bar_w - name_p2.get_width(), bar_y - 25))
        
        # 3. Timer (Centered)
        timer_text = self.font_timer.render(f"{int(match_time):02d}", True, COLOR_WHITE)
        # Draw glowing shadow for timer
        timer_shadow = self.font_timer.render(f"{int(match_time):02d}", True, COLOR_GLOW)
        surface.blit(timer_shadow, (SCREEN_WIDTH // 2 - timer_text.get_width() // 2 + 2, bar_y - 13))
        surface.blit(timer_text, (SCREEN_WIDTH // 2 - timer_text.get_width() // 2, bar_y - 15))

    def draw_combo(self, surface, p1_combo, p2_combo, p1_timer, p2_timer):
        """Displays visual combo count tags if multiple hits landed consecutively."""
        current_time = pygame.time.get_ticks()
        
        # Show P1 Combo
        if p1_combo > 1 and current_time - p1_timer < 1800:
            txt = self.font_combo.render(f"{p1_combo} HITS COMPILED!", True, COLOR_CYAN)
            # Subtle shake
            offset_x = int(math.sin(current_time / 40.0) * 2)
            surface.blit(txt, (80 + offset_x, 90))
            
        # Show P2 Combo
        if p2_combo > 1 and current_time - p2_timer < 1800:
            txt = self.font_combo.render(f"BUG CHAIN: {p2_combo} HITS!", True, COLOR_PINK)
            offset_x = int(math.sin(current_time / 40.0) * 2)
            surface.blit(txt, (SCREEN_WIDTH - 80 - txt.get_width() + offset_x, 90))

    def draw_announcement(self, surface, text, color=COLOR_WHITE):
        """Draws large centered announcements (e.g. ROUND 1, FIGHT, WIN)."""
        ann_text = self.font_announcement.render(text, True, color)
        ann_shadow = self.font_announcement.render(text, True, COLOR_BG)
        
        tx = SCREEN_WIDTH // 2 - ann_text.get_width() // 2
        ty = SCREEN_HEIGHT // 3
        
        # Shadow offset
        surface.blit(ann_shadow, (tx + 4, ty + 4))
        surface.blit(ann_text, (tx, ty))

    def draw_game_over(self, surface, winner_name, winner_color):
        """Draws final game over message and instructions to restart."""
        text_title = f"{winner_name} SECURED THE CPU!"
        title = self.font_announcement.render(text_title, True, winner_color)
        title_shadow = self.font_announcement.render(text_title, True, COLOR_BG)
        
        tx = SCREEN_WIDTH // 2 - title.get_width() // 2
        ty = SCREEN_HEIGHT // 3
        
        surface.blit(title_shadow, (tx + 4, ty + 4))
        surface.blit(title, (tx, ty))

    def draw_instructions(self, surface):
        """Draws controls explanation at the bottom of the screen."""
        p1_ctrl = "[P1]: A/D = Move | W = Jump | J = Light Punch | K = Pointer Slash / Shuriken | Hold A/D Away = Block"
        p2_ctrl = "[P2]: Arrow Keys = Move | Up = Jump | U = Light Punch | I = Slash / Shuriken | Hold Arrows Away = Block"
        
        s1 = self.font_sub.render(p1_ctrl, True, (130, 130, 160))
        s2 = self.font_sub.render(p2_ctrl, True, (130, 130, 160))
        
        surface.blit(s1, (SCREEN_WIDTH // 2 - s1.get_width() // 2, SCREEN_HEIGHT - 65))
        surface.blit(s2, (SCREEN_WIDTH // 2 - s2.get_width() // 2, SCREEN_HEIGHT - 35))

    def reset(self):
        self.p1_ghost_hp = HEALTH_MAX
        self.p2_ghost_hp = HEALTH_MAX

    def draw_main_menu(self, surface, selected_idx, menu_items):
        """Draws the main game menu with high-tech cyberpunk coding theme overlay."""
        # Draw transparent overlay over the background stage to darken it
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 6, 16, 195)) # Translucent dark purple
        surface.blit(overlay, (0, 0))
        
        # Draw game title
        title_text = "FATAL SYNTAX"
        title_shadow = self.font_menu_title.render(title_text, True, COLOR_GLOW)
        title_main = self.font_menu_title.render(title_text, True, COLOR_CYAN)
        
        tx = SCREEN_WIDTH // 2 - title_main.get_width() // 2
        ty = 100
        surface.blit(title_shadow, (tx + 5, ty + 5))
        surface.blit(title_main, (tx, ty))
        
        # Subtitle
        sub_font = pygame.font.SysFont("Courier New", 18, bold=True)
        sub_txt = sub_font.render("v1.4.0", True, COLOR_PINK)
        surface.blit(sub_txt, (SCREEN_WIDTH // 2 - sub_txt.get_width() // 2, ty + 95))
        
        # Draw Menu items
        start_y = 280
        item_gap = 55
        rects = []
        
        for i, item in enumerate(menu_items):
            is_selected = (i == selected_idx)
            color = COLOR_CYAN if is_selected else (150, 150, 180)
            
            item_text = self.font_menu_item.render(item, True, color)
            
            ix = SCREEN_WIDTH // 2 - item_text.get_width() // 2
            iy = start_y + i * item_gap
            
            box_w = item_text.get_width() + 40
            box_h = item_text.get_height() + 10
            row_rect = pygame.Rect(ix - 20, iy - 5, box_w, box_h)
            rects.append(row_rect)
            
            # Draw selector glow box and indicator
            if is_selected:
                # Indicator > outside the box
                indicator_text = self.font_menu_item.render(">", True, color)
                surface.blit(indicator_text, (ix - 45, iy))
                
                # Add pulsing box
                pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() / 100.0))
                pulse = max(0, min(255, pulse))
                
                # Draw translucent fill
                box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
                box_surf.fill((COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], 25))
                surface.blit(box_surf, (ix - 20, iy - 5))
                
                pygame.draw.rect(surface, (COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], pulse), 
                                 row_rect, 2, border_radius=4)
                                 
            surface.blit(item_text, (ix, iy))
            
        # Draw Footer / Help
        help_text = "UP / DOWN Arrows or Mouse to Navigate | CLICK or ENTER to Select"
        help_surf = self.font_menu_help.render(help_text, True, (100, 100, 130))
        surface.blit(help_surf, (SCREEN_WIDTH // 2 - help_surf.get_width() // 2, SCREEN_HEIGHT - 60))
        
        return rects

    def draw_pause_menu(self, surface, selected_idx, menu_items):
        """Draws the translucent pause menu overlay during gameplay."""
        # Translucent dark purple overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((12, 10, 24, 215))
        surface.blit(overlay, (0, 0))
        
        # Pause Title
        if "RETRY" in menu_items:
            title_text = "MATCH CONCLUDED"
        else:
            title_text = "BREAKPOINT (PAUSE)"
        title_shadow = self.font_menu_title.render(title_text, True, COLOR_GLOW)
        title_main = self.font_menu_title.render(title_text, True, COLOR_PINK)
        
        tx = SCREEN_WIDTH // 2 - title_main.get_width() // 2
        ty = 130
        surface.blit(title_shadow, (tx + 4, ty + 4))
        surface.blit(title_main, (tx, ty))
        
        # Draw Pause items
        start_y = 280
        item_gap = 55
        rects = []
        
        for i, item in enumerate(menu_items):
            is_selected = (i == selected_idx)
            color = COLOR_PINK if is_selected else (150, 150, 180)
            
            item_text = self.font_menu_item.render(item, True, color)
            
            ix = SCREEN_WIDTH // 2 - item_text.get_width() // 2
            iy = start_y + i * item_gap
            
            box_w = item_text.get_width() + 40
            box_h = item_text.get_height() + 10
            row_rect = pygame.Rect(ix - 20, iy - 5, box_w, box_h)
            rects.append(row_rect)
            
            if is_selected:
                # Indicator > outside the box
                indicator_text = self.font_menu_item.render(">", True, color)
                surface.blit(indicator_text, (ix - 45, iy))
                
                pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() / 100.0))
                pulse = max(0, min(255, pulse))
                
                # Draw translucent fill
                box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
                box_surf.fill((COLOR_PINK[0], COLOR_PINK[1], COLOR_PINK[2], 25))
                surface.blit(box_surf, (ix - 20, iy - 5))
                
                pygame.draw.rect(surface, (COLOR_PINK[0], COLOR_PINK[1], COLOR_PINK[2], pulse), 
                                 row_rect, 2, border_radius=4)
                                 
            surface.blit(item_text, (ix, iy))
            
        # Draw Help
        help_text = "UP / DOWN Arrows or Mouse to Navigate | CLICK or ENTER to Select | ESC to Resume"
        help_surf = self.font_menu_help.render(help_text, True, (100, 100, 130))
        surface.blit(help_surf, (SCREEN_WIDTH // 2 - help_surf.get_width() // 2, SCREEN_HEIGHT - 60))
        
        return rects

    def draw_settings_menu(self, surface, selected_idx, menu_items, music_vol, sfx_vol, res_width, res_height, is_fullscreen, mouse_pos=(0, 0)):
        """Draws volume, resolution, and display mode configuration screen with interactive buttons."""
        # Translucent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 6, 16, 225))
        surface.blit(overlay, (0, 0))
        
        # Settings Title
        title_text = "SYSTEM SETTINGS"
        title_shadow = self.font_menu_title.render(title_text, True, COLOR_GLOW)
        title_main = self.font_menu_title.render(title_text, True, COLOR_CYAN)
        
        tx = SCREEN_WIDTH // 2 - title_main.get_width() // 2
        ty = 90
        surface.blit(title_shadow, (tx + 4, ty + 4))
        surface.blit(title_main, (tx, ty))
        
        # Draw options
        start_y = 230
        item_gap = 60
        
        main_rects = []
        music_left_rect = pygame.Rect(0, 0, 0, 0)
        music_right_rect = pygame.Rect(0, 0, 0, 0)
        sfx_left_rect = pygame.Rect(0, 0, 0, 0)
        sfx_right_rect = pygame.Rect(0, 0, 0, 0)
        res_left_rect = pygame.Rect(0, 0, 0, 0)
        res_right_rect = pygame.Rect(0, 0, 0, 0)
        mode_left_rect = pygame.Rect(0, 0, 0, 0)
        mode_right_rect = pygame.Rect(0, 0, 0, 0)
        
        for i, item in enumerate(menu_items):
            is_selected = (i == selected_idx)
            color = COLOR_CYAN if is_selected else (150, 150, 180)
            iy = start_y + i * item_gap
            
            # Special render for locked resolution under Fullscreen mode
            if i == 2 and is_fullscreen:
                label_text = f"SCREEN RESOLUTION: {res_width}x{res_height} (AUTO)"
                label_surf = self.font_menu_item.render(label_text, True, color)
                ix = SCREEN_WIDTH // 2 - label_surf.get_width() // 2
                
                box_w = label_surf.get_width() + 40
                box_h = label_surf.get_height() + 10
                row_rect = pygame.Rect(ix - 20, iy - 5, box_w, box_h)
                main_rects.append(row_rect)
                
                surface.blit(label_surf, (ix, iy))
                
                if is_selected:
                    indicator_text = self.font_menu_item.render(">", True, color)
                    surface.blit(indicator_text, (ix - 45, iy))
                    
                    pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() / 100.0))
                    pulse = max(0, min(255, pulse))
                    
                    box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
                    box_surf.fill((COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], 25))
                    surface.blit(box_surf, (ix - 20, iy - 5))
                    
                    pygame.draw.rect(surface, (COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], pulse), 
                                     row_rect, 2, border_radius=4)
                continue
            
            if i in (0, 1, 2, 3):
                # We have a line with < and > buttons
                btn_left_text = " < "
                btn_right_text = " > "
                
                if i == 0:
                    label_text = f"{item}:  "
                    vol_pct = int(music_vol * 100)
                    slider_len = 15
                    filled = int(music_vol * slider_len)
                    slider_str = "[" + "=" * filled + " " * (slider_len - filled) + "]"
                    value_text = f"{slider_str} {vol_pct}%"
                elif i == 1:
                    label_text = f"{item}:    "
                    vol_pct = int(sfx_vol * 100)
                    slider_len = 15
                    filled = int(sfx_vol * slider_len)
                    slider_str = "[" + "=" * filled + " " * (slider_len - filled) + "]"
                    value_text = f"{slider_str} {vol_pct}%"
                elif i == 2:
                    label_text = "SCREEN RESOLUTION: "
                    value_text = f"{res_width}x{res_height}"
                elif i == 3:
                    label_text = "DISPLAY MODE:      "
                    value_text = "FULLSCREEN" if is_fullscreen else "WINDOWED"
                
                # Render pieces
                label_surf = self.font_menu_item.render(label_text, True, color)
                value_surf = self.font_menu_item.render(value_text, True, color)
                
                # Calculate widths and total width
                btn_l_w = self.font_menu_item.size(btn_left_text)[0]
                btn_r_w = self.font_menu_item.size(btn_right_text)[0]
                total_w = label_surf.get_width() + btn_l_w + value_surf.get_width() + btn_r_w
                start_x = SCREEN_WIDTH // 2 - total_w // 2
                
                btn_l_x = start_x + label_surf.get_width()
                value_x = btn_l_x + btn_l_w
                btn_r_x = value_x + value_surf.get_width()
                
                # Define button rects
                btn_l_rect = pygame.Rect(btn_l_x, iy - 5, btn_l_w, label_surf.get_height() + 10)
                btn_r_rect = pygame.Rect(btn_r_x, iy - 5, btn_r_w, label_surf.get_height() + 10)
                
                # Assign to correct option
                if i == 0:
                    music_left_rect = btn_l_rect
                    music_right_rect = btn_r_rect
                elif i == 1:
                    sfx_left_rect = btn_l_rect
                    sfx_right_rect = btn_r_rect
                elif i == 2:
                    res_left_rect = btn_l_rect
                    res_right_rect = btn_r_rect
                elif i == 3:
                    mode_left_rect = btn_l_rect
                    mode_right_rect = btn_r_rect
                    
                # Determine button colors based on hover
                left_hover = btn_l_rect.collidepoint(mouse_pos)
                right_hover = btn_r_rect.collidepoint(mouse_pos)
                
                color_l = COLOR_PINK if left_hover else color
                color_r = COLOR_PINK if right_hover else color
                
                btn_l_surf = self.font_menu_item.render(btn_left_text, True, color_l)
                btn_r_surf = self.font_menu_item.render(btn_right_text, True, color_r)
                
                # Bounding box for row selection
                box_w = total_w + 40
                box_h = label_surf.get_height() + 10
                row_rect = pygame.Rect(start_x - 20, iy - 5, box_w, box_h)
                main_rects.append(row_rect)
                
                # Blit the segments
                surface.blit(label_surf, (start_x, iy))
                surface.blit(btn_l_surf, (btn_l_x, iy))
                surface.blit(value_surf, (value_x, iy))
                surface.blit(btn_r_surf, (btn_r_x, iy))
                
                # Draw selection box
                if is_selected:
                    # Indicator
                    indicator_text = self.font_menu_item.render(">", True, color)
                    surface.blit(indicator_text, (start_x - 45, iy))
                    
                    pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() / 100.0))
                    pulse = max(0, min(255, pulse))
                    
                    box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
                    box_surf.fill((COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], 25))
                    surface.blit(box_surf, (start_x - 20, iy - 5))
                    
                    pygame.draw.rect(surface, (COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], pulse), 
                                     row_rect, 2, border_radius=4)
            else:
                # Back Option (Confirm & Return)
                item_text = self.font_menu_item.render(item, True, color)
                ix = SCREEN_WIDTH // 2 - item_text.get_width() // 2
                
                box_w = item_text.get_width() + 40
                box_h = item_text.get_height() + 10
                row_rect = pygame.Rect(ix - 20, iy - 5, box_w, box_h)
                main_rects.append(row_rect)
                
                if is_selected:
                    indicator_text = self.font_menu_item.render(">", True, color)
                    surface.blit(indicator_text, (ix - 45, iy))
                    
                    pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() / 100.0))
                    pulse = max(0, min(255, pulse))
                    
                    box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
                    box_surf.fill((COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], 25))
                    surface.blit(box_surf, (ix - 20, iy - 5))
                    
                    pygame.draw.rect(surface, (COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], pulse), 
                                     row_rect, 2, border_radius=4)
                                     
                surface.blit(item_text, (ix, iy))
                
        # Draw Help
        help_text = "Mouse Hover to Select | LEFT / RIGHT or Click < / > to Adjust Settings"
        help_surf = self.font_menu_help.render(help_text, True, (100, 100, 130))
        surface.blit(help_surf, (SCREEN_WIDTH // 2 - help_surf.get_width() // 2, SCREEN_HEIGHT - 60))
        
        return main_rects, music_left_rect, music_right_rect, sfx_left_rect, sfx_right_rect, res_left_rect, res_right_rect, mode_left_rect, mode_right_rect

    def draw_char_select(self, surface, p1_idx, p2_idx, p1_chosen, p2_chosen, is_ai, is_training, p1_idle_surf, p2_idle_surf, mouse_pos=(0, 0)):
        """Draws the cyberpunk character selection screen."""
        # Translucent dark purple overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 6, 16, 230))
        surface.blit(overlay, (0, 0))
        
        # Title
        title_text = "SELECT FIGHTING INSTANCE"
        title_shadow = self.font_menu_title.render(title_text, True, COLOR_GLOW)
        title_main = self.font_menu_title.render(title_text, True, COLOR_CYAN)
        surface.blit(title_shadow, (SCREEN_WIDTH // 2 - title_main.get_width() // 2 + 4, 60 + 4))
        surface.blit(title_main, (SCREEN_WIDTH // 2 - title_main.get_width() // 2, 60))
        
        # Status Instruction
        if not p1_chosen:
            status_text = "PLAYER 1: SELECT INSTANCE"
            status_color = COLOR_CYAN
        elif not p2_chosen:
            status_text = "CPU: SELECT INSTANCE" if is_ai or is_training else "PLAYER 2: SELECT INSTANCE"
            status_color = COLOR_PINK
        else:
            status_text = "READY! LOADING INSTANCES..."
            status_color = COLOR_GOLD
            
        status_surf = self.font_sub.render(status_text, True, status_color)
        surface.blit(status_surf, (SCREEN_WIDTH // 2 - status_surf.get_width() // 2, 160))
        
        # Define Cards
        card_w, card_h = 320, 360
        card1_rect = pygame.Rect(250, 210, card_w, card_h)
        card2_rect = pygame.Rect(710, 210, card_w, card_h)
        
        cards = [
            {"rect": card1_rect, "name": "COMPILER", "role": "MELEE SPECIALIST", "desc": "Code Warrior - Punch & Pointer Slash", "color": COLOR_CYAN, "surf": p1_idle_surf},
            {"rect": card2_rect, "name": "SCRIPT_KIDDIE", "role": "RANGED SPECIALIST", "desc": "Bug Caster - Melee & Throw Shurikens", "color": COLOR_PINK, "surf": p2_idle_surf}
        ]
        
        for idx, card in enumerate(cards):
            rect = card["rect"]
            is_p1_hover = (p1_idx == idx)
            is_p2_hover = (p2_idx == idx)
            
            # Hover detection for mouse
            mouse_hover = rect.collidepoint(mouse_pos)
            
            # Background panel
            bg_panel = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
            if mouse_hover or is_p1_hover or is_p2_hover:
                bg_panel.fill((20, 15, 35, 180))
            else:
                bg_panel.fill((10, 8, 20, 140))
            surface.blit(bg_panel, (rect.x, rect.y))
            
            # Border styling
            border_color = (100, 100, 130)
            border_thick = 2
            
            if is_p1_hover and not p1_chosen:
                border_color = COLOR_CYAN
                border_thick = 4
            elif is_p2_hover and p1_chosen and not p2_chosen:
                border_color = COLOR_PINK
                border_thick = 4
            elif mouse_hover:
                border_color = COLOR_GOLD
                border_thick = 3
                
            pygame.draw.rect(surface, border_color, rect, border_thick, border_radius=8)
            
            # Draw Character Sprite scaled up inside card
            if card["surf"]:
                scaled_surf = pygame.transform.scale(card["surf"], (192, 192))
                surface.blit(scaled_surf, (rect.x + (card_w - 192) // 2, rect.y + 30))
                
            # Draw labels
            name_surf = self.font_combo.render(card["name"], True, card["color"])
            role_surf = self.font_name.render(card["role"], True, COLOR_WHITE)
            desc_surf = self.font_menu_help.render(card["desc"], True, (160, 160, 190))
            
            surface.blit(name_surf, (rect.x + (card_w - name_surf.get_width()) // 2, rect.y + 230))
            surface.blit(role_surf, (rect.x + (card_w - role_surf.get_width()) // 2, rect.y + 275))
            surface.blit(desc_surf, (rect.x + (card_w - desc_surf.get_width()) // 2, rect.y + 310))
            
            # Draw selection badge overlays
            if p1_chosen and p1_idx == idx:
                badge = self.font_name.render("P1 SELECTED", True, COLOR_CYAN)
                badge_surf = pygame.Surface((badge.get_width() + 20, 30), pygame.SRCALPHA)
                badge_surf.fill((0, 240, 255, 60))
                pygame.draw.rect(badge_surf, COLOR_CYAN, (0, 0, badge_surf.get_width(), 30), 1)
                badge_surf.blit(badge, (10, 5))
                surface.blit(badge_surf, (rect.x + (card_w - badge_surf.get_width()) // 2, rect.y - 15))
                
            if p2_chosen and p2_idx == idx:
                p2_label = "CPU SELECTED" if is_ai or is_training else "P2 SELECTED"
                badge = self.font_name.render(p2_label, True, COLOR_PINK)
                badge_surf = pygame.Surface((badge.get_width() + 20, 30), pygame.SRCALPHA)
                badge_surf.fill((255, 0, 128, 60))
                pygame.draw.rect(badge_surf, COLOR_PINK, (0, 0, badge_surf.get_width(), 30), 1)
                badge_surf.blit(badge, (10, 5))
                surface.blit(badge_surf, (rect.x + (card_w - badge_surf.get_width()) // 2, rect.y + card_h - 15))
                
        # Draw Help Footer
        help_text = "A / D or Arrow Keys or Hover Mouse to Nav | Enter / Space or Click to Select | Esc to Back"
        help_surf = self.font_menu_help.render(help_text, True, (100, 100, 130))
        surface.blit(help_surf, (SCREEN_WIDTH // 2 - help_surf.get_width() // 2, SCREEN_HEIGHT - 40))
        
        return card1_rect, card2_rect
