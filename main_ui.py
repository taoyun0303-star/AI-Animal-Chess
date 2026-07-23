"""
Animal Chess AI - Main User Interface
-------------------------------------
The entry point of the application. Handles the game loop, rendering (Pygame),
user input, and integration with the AI Strategy module.

Key Features:
- Modular Algorithm Selection (Negamax, MCTS, Hybrid RL)
- Automated Machine-to-Machine (M2M) Testing Interface
- High-DPI Scaling Support
"""

from pathlib import Path

import pygame
import sys
import os
import time
import datetime
import ctypes
import platform
from typing import List, Tuple, Optional, Dict

from animalchess.game_setup import create_initial_board
from animalchess.settings import ANIMAL_NAMES
import animalchess.strategy as strategy

# This assumes database.py is in the ROOT directory, alongside main_ui.py
import database

# ==========================================
# CONSTANTS & CONFIGURATION
# ==========================================
UI_SCALE = 2.0 

# Window Dimensions
WINDOW_WIDTH = int(900 * UI_SCALE)
WINDOW_HEIGHT = int(750 * UI_SCALE)
BOARD_PIXEL_WIDTH = int(500 * UI_SCALE)
BOARD_PIXEL_HEIGHT = int(390 * UI_SCALE)

# Asset Paths. Resolve from this file so the game can be launched from any directory.
PROJECT_ROOT = Path(__file__).resolve().parent
ASSETS_DIR = PROJECT_ROOT / 'assets'
MENU_UI_DIR = ASSETS_DIR / 'main_menu'
GAME_UI_DIR = ASSETS_DIR / 'UI_element'
BOARD_IMG_PATH = ASSETS_DIR / 'Board' / 'board.jpg'
PIECES_DIR = ASSETS_DIR / 'Pieces'
SOUND_DIR = ASSETS_DIR / 'Sound'
FONT_PATH = None  # Use default system font

# Layout Calculations
BOARD_OFFSET_X = (WINDOW_WIDTH - BOARD_PIXEL_WIDTH) / 2
BOARD_OFFSET_Y = (WINDOW_HEIGHT - BOARD_PIXEL_HEIGHT) / 2
CELL_WIDTH = BOARD_PIXEL_WIDTH / 9
CELL_HEIGHT = BOARD_PIXEL_HEIGHT / 7
GRID_START_X = BOARD_OFFSET_X + CELL_WIDTH / 2
GRID_START_Y = BOARD_OFFSET_Y + CELL_HEIGHT / 2 + (10 * UI_SCALE) 
PIECE_WIDTH = int(CELL_WIDTH * 0.8)
PIECE_HEIGHT = int(CELL_HEIGHT * 0.8)

# High DPI Scaling for Windows
if platform.system() == "Windows":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception as e:
        print(f"High DPI setup failed: {e}")


class Button:
    """
    A customizable UI Button class with hover effects.
    """
    def __init__(self, image: pygame.Surface, pos: Tuple[int, int], scale: float = 1.0):
        self.original_image = image
        self.scale = scale
        width = int(self.original_image.get_width() * self.scale)
        height = int(self.original_image.get_height() * self.scale)
        self.image = pygame.transform.scale(self.original_image, (width, height))
        self.rect = self.image.get_rect(center=pos)
        self.is_hovered = False

    def update_image(self, new_image: pygame.Surface):
        """Updates the button image dynamically (e.g., sound toggle)."""
        self.original_image = new_image
        width = int(self.original_image.get_width() * self.scale)
        height = int(self.original_image.get_height() * self.scale)
        self.image = pygame.transform.scale(self.original_image, (width, height))
        center = self.rect.center
        self.rect = self.image.get_rect(center=center)

    def check_hover(self, mouse_pos: Tuple[int, int]):
        """Updates hover state based on mouse position."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def check_clicked(self, mouse_pos: Tuple[int, int]) -> bool:
        """Checks if the button is clicked."""
        return self.rect.collidepoint(mouse_pos)

    def draw(self, surface: pygame.Surface):
        """Draws the button on the screen with hover scaling effect."""
        current_image = self.image
        if self.is_hovered:
            # Scale up by 10% on hover
            width = int(self.original_image.get_width() * self.scale * 1.1)
            height = int(self.original_image.get_height() * self.scale * 1.1)
            current_image = pygame.transform.scale(self.original_image, (width, height))
        
        rect = current_image.get_rect(center=self.rect.center)
        surface.blit(current_image, rect)
        return rect


class Game:
    """
    Main Game Controller.
    Manages state, resources, logic updates, and rendering.
    """
    def __init__(self):
        # Audio Initialization
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        pygame.mixer.init()
        
        # Display Setup
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("AI Animal Chess - Ultimate Edition")
        self.clock = pygame.time.Clock()
        self.is_running = True
        
        # Game State Management
        self.game_state = "start_menu" 
        self.winner = None
        self.players = {1: "human", 0: "ai"}  # 1=Red(First), 0=Blue(Second)
        self.ai_thinking = False
        self.sound_enabled = True
        self.buttons: Dict[str, List[Button]] = {}
        
        # AI Configuration
        self.ai_difficulty = 3 # Default: Medium
        self.selected_algorithm = "negamax"
        self.m2m_red_algo = None
        self.m2m_blue_algo = None
        
        # Logic Timing
        self.last_action_time = time.time()
        self.auto_play_threshold = 120  # Seconds before auto-move help
        self.show_help = False
        self.status_message = ""
        self.status_message_until = 0.0
        self.ai_panel = {
            "status": "Ready",
            "team": None,
            "algorithm": "—",
            "budget": "—",
            "last_seconds": None,
        }

        # Initialization
        self.load_assets()
        # If loading failed, stop immediately to avoid crashes
        if not self.is_running:
            return

        self.setup_menu()
        self.setup_algo_ui() 
        self.setup_game_ui()
        self.setup_game_over_ui()

    def load_assets(self):
        """Load all images, fonts, and sound assets."""
        try:
            # Board
            self.board_image = pygame.transform.scale(
                pygame.image.load(BOARD_IMG_PATH).convert(), (WINDOW_WIDTH, WINDOW_HEIGHT)
            )
            
            # Pieces
            self.piece_images = {}
            # Map English piece names to the existing localized asset filenames.
            piece_asset_names = {
                "Mouse": "\u8001\u9f20", "Cat": "\u732b", "Dog": "\u72d7", "Wolf": "\u72fc",
                "Panther": "\u8c79\u5b50", "Tiger": "\u8001\u864e", "Lion": "\u72ee\u5b50", "Elephant": "\u8c61"
            }
            teams_map = {0: "\u84dd", 1: "\u7ea2"}
            
            for team_id, team_color in teams_map.items():
                for en_name in ANIMAL_NAMES:
                    asset_name = piece_asset_names.get(en_name, en_name)
                    file_name = f"{team_color}-{asset_name}.png"
                    path = os.path.join(PIECES_DIR, file_name)
                    try:
                        image = pygame.image.load(path).convert_alpha()
                        # Store using English key: "0-Mouse"
                        self.piece_images[f"{team_id}-{en_name}"] = pygame.transform.smoothscale(image, (PIECE_WIDTH, PIECE_HEIGHT))
                    except FileNotFoundError:
                        print(f"Warning: Missing asset {path}")

            # Terrain Elements (Traps/Dens)
            self.terrain_images = {}
            terrain_files = {
                'den_left': '\u6d1e\u7a74\u5de6.png',
                'den_right': '\u6d1e\u7a74\u53f3.png',
                'trap_left': '\u9677\u9631\u5de6.png',
                'trap_right': '\u9677\u9631\u53f3.png',
            }
            for key, filename in terrain_files.items():
                try:
                    full_path = os.path.join(GAME_UI_DIR, filename)
                    image = pygame.image.load(full_path).convert_alpha()
                    self.terrain_images[key] = pygame.transform.scale(image, (int(CELL_WIDTH), int(CELL_HEIGHT)))
                except FileNotFoundError: pass

            # Highlights
            self.selection_highlight = pygame.Surface((PIECE_WIDTH*1.2, PIECE_HEIGHT*1.2), pygame.SRCALPHA)
            pygame.draw.circle(self.selection_highlight, (255, 255, 0, 128), self.selection_highlight.get_rect().center, int(PIECE_WIDTH*0.6))
            self.move_highlight = pygame.Surface((CELL_WIDTH, CELL_HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(self.move_highlight, (0, 255, 0, 100), self.move_highlight.get_rect().center, int(CELL_WIDTH*0.2))

            # Fonts
            self.game_over_font = pygame.font.Font(FONT_PATH, int(80 * UI_SCALE))
            self.title_font = pygame.font.Font(FONT_PATH, int(40 * UI_SCALE)) 
            self.help_font = pygame.font.Font(FONT_PATH, int(18 * UI_SCALE))
            self.panel_font = pygame.font.Font(FONT_PATH, int(14 * UI_SCALE))

            # Sounds
            self.sounds = {}
            sound_files = {'click': 'click.mp3', 'move': 'move.wav', 'capture': 'capture.mp3', 'win': 'win.mp3', 'lose': 'lose.mp3'}
            for name, filename in sound_files.items():
                try: 
                    self.sounds[name] = pygame.mixer.Sound(os.path.join(SOUND_DIR, filename))
                except FileNotFoundError: pass

            # UI Images
            self.ui_images = {}
            menu_files = {
                'menu_bg': 'menu_background.png', 'title': 'title.png',
                'vs_ai': 'vs_ai.png', 'ai_vs_ai': 'ai_vs_ai.png', 'quit': 'quit.png',
                'easy': 'easy.png', 'medium': 'medium.png', 'hard': 'hard.png', 'back': 'back.png',
                'algo_classic': '\u7ecf\u5178\u7b97\u6cd5.png',
                'algo_new': '\u65b0\u578b\u7b97\u6cd5.png',
                'algo_rl': 'Evolution.png', 
                'next_step': 'Next_Step.png' 
            }
            for name, filename in menu_files.items():
                try: 
                    self.ui_images[name] = pygame.image.load(os.path.join(MENU_UI_DIR, filename)).convert_alpha()
                except FileNotFoundError: pass

            game_ui_files = {
                'ingame_restart': 'ingame_restart.png', 'ingame_surrender': 'ingame_surrender.png',
                'ingame_menu': 'ingame_menu.png', 'icon_sound_on': 'icon_sound_on.png', 'icon_sound_off': 'icon_sound_off.png',
                'sound_bg': '\u83dc\u5355-\u97f3\u6548\u5f00\u5173.png',
                'btn_return_menu': '\u8fd4\u56de\u83dc\u5355.png',
                'btn_new_game': 'new_game.png',
                'btn_start': '\u83dc\u5355-\u5f00\u59cb\u6e38\u620f.png'
            }
            for name, filename in game_ui_files.items():
                try: 
                    self.ui_images[name] = pygame.image.load(os.path.join(GAME_UI_DIR, filename)).convert_alpha()
                except FileNotFoundError: pass

            self.menu_bg_scaled = pygame.transform.scale(self.ui_images['menu_bg'], (WINDOW_WIDTH, WINDOW_HEIGHT))
            
            # Checkmark for selection
            check_img = self.ui_images['icon_sound_on']
            scale_check = 0.3 * UI_SCALE 
            self.checkmark_img = pygame.transform.smoothscale(check_img, (int(check_img.get_width()*scale_check), int(check_img.get_height()*scale_check)))

            print("Assets loaded successfully.")

        except Exception as e:
            print(f"CRITICAL ERROR: Failed to load assets! {e}")
            self.is_running = False

    def setup_menu(self):
        """Initialize Start Menu Buttons."""
        cx, cy = WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2
        btn_scale = 0.4 * UI_SCALE 
        
        self.buttons['start_menu'] = [
            Button(self.ui_images['vs_ai'], (cx, cy + 80*UI_SCALE), scale=btn_scale),
            Button(self.ui_images['ai_vs_ai'], (cx, cy + 160*UI_SCALE), scale=btn_scale),
            Button(self.ui_images['quit'], (cx, cy + 240*UI_SCALE), scale=btn_scale)
        ]
        
        # Difficulty Select Buttons
        gap_x = 260 * UI_SCALE
        y_pos_diff = cy + 140 * UI_SCALE
        y_pos_bottom = cy + 260 * UI_SCALE
        bottom_gap = 150 * UI_SCALE
        
        btn_easy = Button(self.ui_images['easy'], (cx - gap_x, y_pos_diff), scale=btn_scale)
        btn_med = Button(self.ui_images['medium'], (cx, y_pos_diff), scale=btn_scale)
        btn_hard = Button(self.ui_images['hard'], (cx + gap_x, y_pos_diff), scale=btn_scale)
        
        btn_start_game = Button(self.ui_images['btn_start'], (cx - bottom_gap, y_pos_bottom), scale=btn_scale)
        btn_back_diff = Button(self.ui_images['back'], (cx + bottom_gap, y_pos_bottom), scale=btn_scale)
        
        self.buttons['difficulty_select'] = [btn_easy, btn_med, btn_hard, btn_start_game, btn_back_diff]

    def setup_algo_ui(self):
        """Initialize Algorithm Selection Buttons."""
        cx, cy = WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2
        scale = 0.4 * UI_SCALE
        gap_x = 250 * UI_SCALE
        y_pos_algo = cy + 140 * UI_SCALE
        
        # Algorithm Icons
        btn_classic = Button(self.ui_images['algo_classic'], (cx - gap_x, y_pos_algo), scale=scale)
        btn_mcts = Button(self.ui_images['algo_new'], (cx, y_pos_algo), scale=scale)
        btn_rl = Button(self.ui_images['algo_rl'], (cx + gap_x, y_pos_algo), scale=scale)
        
        y_pos_bottom = cy + 250 * UI_SCALE
        bottom_gap = 150 * UI_SCALE 
        
        btn_next = Button(self.ui_images['next_step'], (cx - bottom_gap, y_pos_bottom), scale=scale)
        btn_back = Button(self.ui_images['back'], (cx + bottom_gap, y_pos_bottom), scale=scale)
        
        # 1. Human vs AI: Select Algo
        self.buttons['algorithm_select'] = [btn_classic, btn_mcts, btn_rl, btn_next, btn_back]
        
        # 2. AI vs AI: Select Red Algo
        self.buttons['select_red_ai'] = [btn_classic, btn_mcts, btn_rl, btn_next, btn_back]
        
        # 3. AI vs AI: Select Blue Algo (Has Start instead of Next)
        btn_start_m2m = Button(self.ui_images['btn_start'], (cx - bottom_gap, y_pos_bottom), scale=scale)
        self.buttons['select_blue_ai'] = [btn_classic, btn_mcts, btn_rl, btn_start_m2m, btn_back]

    def setup_game_ui(self):
        """Initialize In-Game Buttons."""
        scale = 0.4 * UI_SCALE
        top_y = 50 * UI_SCALE
        
        self.btn_restart = Button(self.ui_images['ingame_restart'], (130 * UI_SCALE, top_y), scale=scale)
        right_start_x = WINDOW_WIDTH - (60 * UI_SCALE)
        gap = 100 * UI_SCALE
        
        self.btn_menu = Button(self.ui_images['ingame_menu'], (right_start_x, top_y), scale=scale)
        self.btn_surrender = Button(self.ui_images['ingame_surrender'], (right_start_x - gap, top_y), scale=scale)
        
        # Create Sound Toggle Button Images
        def make_sound_btn_img(bg, icon):
            base = bg.copy()
            icon_h = int(bg.get_height() * 0.6)
            ratio = icon_h / icon.get_height()
            icon_w = int(icon.get_width() * ratio)
            icon_s = pygame.transform.smoothscale(icon, (icon_w, icon_h))
            base.blit(icon_s, (bg.get_width() - icon_w, bg.get_height() - icon_h))
            return base
        
        self.sound_img_on = make_sound_btn_img(self.ui_images['sound_bg'], self.ui_images['icon_sound_on'])
        self.sound_img_off = make_sound_btn_img(self.ui_images['sound_bg'], self.ui_images['icon_sound_off'])
        self.btn_sound = Button(self.sound_img_on, (right_start_x - gap * 2, top_y), scale=0.4 * UI_SCALE)
        
        self.buttons['playing'] = [self.btn_restart, self.btn_menu, self.btn_surrender, self.btn_sound]

    def setup_game_over_ui(self):
        """Initialize Game Over Screen Buttons."""
        cx, cy = WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + (100 * UI_SCALE)
        self.btn_go_new = Button(self.ui_images['btn_new_game'], (cx - 120*UI_SCALE, cy), scale=0.5*UI_SCALE)
        self.btn_go_menu = Button(self.ui_images['btn_return_menu'], (cx + 120*UI_SCALE, cy), scale=0.5*UI_SCALE)
        self.buttons['game_over'] = [self.btn_go_new, self.btn_go_menu]

    def start_game(self, mode: str, difficulty: int = 3):
        """Resets the board and starts the game loop."""
        self.game_mode = mode
        self.ai_difficulty = difficulty
        self.setup_backend()
        self.game_state = "playing"
        self.show_help = False
        self.status_message = ""
        self.ai_panel = {
            "status": "Waiting for first move",
            "team": 1,
            "algorithm": "Human" if mode == "vs_ai" else self.m2m_red_algo.upper(),
            "budget": "Click a red piece" if mode == "vs_ai" else "Preparing AI match",
            "last_seconds": None,
        }
        
        if mode == 'ai_vs_ai':
            self.players = {1: "ai", 0: "ai"}
        else:
            self.players = {1: "human", 0: "ai"}
            
        self.last_action_time = time.time()
        print(f"Game Started! Mode: {mode}, Difficulty: {difficulty}")

    def setup_backend(self):
        """Load a validated initial board without coupling setup to the UI."""
        self.winner = None
        try:
            self.board = create_initial_board()
        except Exception as e:
            print(f"Error initializing backend: {e}")
            self.is_running = False

    def play_sound(self, name: str):
        if self.sound_enabled and name in self.sounds:
            self.sounds[name].play()

    def run(self):
        """Main Game Loop."""
        while self.is_running:
            mouse_pos = pygame.mouse.get_pos()
            self.process_events(mouse_pos)
            
            if self.game_state == 'playing':
                self.update_logic()
                
            self.render_graphics(mouse_pos)
            self.clock.tick(60)
            
        pygame.quit()
        sys.exit()

    def process_events(self, mouse_pos):
        """Handle input events based on current game state."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False

            if event.type == pygame.KEYDOWN and self.game_state == 'playing':
                if event.key == pygame.K_F1:
                    self.show_help = not self.show_help
                elif event.key == pygame.K_u:
                    self.undo_human_round()
                 
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.last_action_time = time.time()

                # --- State: Start Menu ---
                if self.game_state == 'start_menu':
                    if self.buttons['start_menu'][0].check_clicked(mouse_pos): 
                        self.game_state = 'algorithm_select'; self.selected_algorithm = 'negamax'; self.play_sound('click')
                    elif self.buttons['start_menu'][1].check_clicked(mouse_pos): 
                        self.game_state = 'select_red_ai'; self.m2m_red_algo = 'mcts'; self.play_sound('click')
                    elif self.buttons['start_menu'][2].check_clicked(mouse_pos): 
                        self.is_running = False

                # --- State: Algo Selection (H2M) ---
                elif self.game_state == 'algorithm_select':
                    if self.buttons['algorithm_select'][0].check_clicked(mouse_pos): self.selected_algorithm = 'negamax'; self.play_sound('click')
                    elif self.buttons['algorithm_select'][1].check_clicked(mouse_pos): self.selected_algorithm = 'mcts'; self.play_sound('click')
                    elif self.buttons['algorithm_select'][2].check_clicked(mouse_pos): self.selected_algorithm = 'rl'; self.play_sound('click')
                    
                    elif self.buttons['algorithm_select'][3].check_clicked(mouse_pos): # Next
                        if self.selected_algorithm == 'rl':
                            # RL skips difficulty selection
                            self.start_game('vs_ai', 3) 
                        else:
                            self.game_state = 'difficulty_select'
                        self.play_sound('click')
                    
                    elif self.buttons['algorithm_select'][4].check_clicked(mouse_pos): # Back
                        self.game_state = 'start_menu'; self.play_sound('click')

                # --- State: Difficulty Selection ---
                elif self.game_state == 'difficulty_select':
                    if self.buttons['difficulty_select'][0].check_clicked(mouse_pos): self.ai_difficulty = 2; self.play_sound('click')
                    elif self.buttons['difficulty_select'][1].check_clicked(mouse_pos): self.ai_difficulty = 3; self.play_sound('click')
                    elif self.buttons['difficulty_select'][2].check_clicked(mouse_pos): self.ai_difficulty = 4; self.play_sound('click')
                    elif self.buttons['difficulty_select'][3].check_clicked(mouse_pos): # Start
                        self.start_game('vs_ai', self.ai_difficulty); self.play_sound('click')
                    elif self.buttons['difficulty_select'][4].check_clicked(mouse_pos): # Back
                        self.game_state = 'algorithm_select'; self.play_sound('click')

                # --- State: Select Red AI (M2M) ---
                elif self.game_state == 'select_red_ai':
                    if self.buttons['select_red_ai'][0].check_clicked(mouse_pos): self.m2m_red_algo = 'negamax'; self.play_sound('click')
                    elif self.buttons['select_red_ai'][1].check_clicked(mouse_pos): self.m2m_red_algo = 'mcts'; self.play_sound('click')
                    elif self.buttons['select_red_ai'][2].check_clicked(mouse_pos): self.m2m_red_algo = 'rl'; self.play_sound('click')
                    
                    elif self.buttons['select_red_ai'][3].check_clicked(mouse_pos): # Next
                        self.game_state = 'select_blue_ai'; self.m2m_blue_algo = 'negamax'; self.play_sound('click')
                    
                    elif self.buttons['select_red_ai'][4].check_clicked(mouse_pos): # Back
                        self.game_state = 'start_menu'; self.play_sound('click')

                # --- State: Select Blue AI (M2M) ---
                elif self.game_state == 'select_blue_ai':
                    if self.buttons['select_blue_ai'][0].check_clicked(mouse_pos): self.m2m_blue_algo = 'negamax'; self.play_sound('click')
                    elif self.buttons['select_blue_ai'][1].check_clicked(mouse_pos): self.m2m_blue_algo = 'mcts'; self.play_sound('click')
                    elif self.buttons['select_blue_ai'][2].check_clicked(mouse_pos): self.m2m_blue_algo = 'rl'; self.play_sound('click')
                    
                    elif self.buttons['select_blue_ai'][3].check_clicked(mouse_pos): # Start
                        self.start_game('ai_vs_ai'); self.play_sound('click')
                    
                    elif self.buttons['select_blue_ai'][4].check_clicked(mouse_pos): # Back
                        self.game_state = 'select_red_ai'; self.play_sound('click')

                # --- State: Playing ---
                elif self.game_state == 'playing':
                    if self.btn_sound.check_clicked(mouse_pos):
                        self.sound_enabled = not self.sound_enabled
                        new_img = self.sound_img_on if self.sound_enabled else self.sound_img_off
                        self.btn_sound.update_image(new_img); self.play_sound('click'); return
                    
                    if self.btn_restart.check_clicked(mouse_pos): 
                        self.start_game(self.game_mode, self.ai_difficulty); self.play_sound('click'); return
                    
                    if self.btn_surrender.check_clicked(mouse_pos):
                        if self.players.get(1) == "human": 
                            self.game_state = "game_over"; self.winner = 0; self.play_sound('lose'); self.record_game_result()
                        return
                    
                    if self.btn_menu.check_clicked(mouse_pos): 
                        self.game_state = "start_menu"; self.play_sound('click'); return
                    
                    # Human Move
                    if self.players.get(self.board.turn) == "human" and not self.ai_thinking:
                        grid_pos = self.pixel_to_grid(mouse_pos)
                        if grid_pos: 
                            self.board.click_pos.append(grid_pos)
                            self.board.reponse_click()
                            self.play_sound('click')
                
                # --- State: Game Over ---
                elif self.game_state == 'game_over':
                    if self.btn_go_new.check_clicked(mouse_pos): 
                        self.start_game(self.game_mode, self.ai_difficulty); self.play_sound('click')
                    elif self.btn_go_menu.check_clicked(mouse_pos): 
                        self.game_state = "start_menu"; self.play_sound('click')

    def set_status_message(self, message: str, duration: float = 4.0):
        """Show a short, non-blocking status message on the board."""
        self.status_message = message
        self.status_message_until = time.time() + duration

    def undo_human_round(self):
        """Undo the latest human+AI exchange in a Human vs AI game."""
        if self.game_mode != "vs_ai" or self.ai_thinking:
            self.set_status_message("Undo is available in Human vs AI games only.")
            return
        if not self.board.move_history:
            self.set_status_message("There is no completed round to undo.")
            return

        undone_moves = 0
        if self.board.turn == 1:
            self.board.undo_move()  # AI move: restores Blue's turn.
            undone_moves += 1
        if self.board.move_history and self.board.turn == 0:
            self.board.undo_move()  # Human move: restores Red's turn.
            undone_moves += 1
        self.board.piece_picked = None
        self.last_action_time = time.time()
        self.set_status_message(f"Undid {undone_moves} move(s).")

    def record_game_result(self):
        """Saves the game outcome to the database."""
        p1_type = self.players.get(1, 'unknown')
        p2_type = self.players.get(0, 'unknown')
        ai1_algo = None; ai1_diff = None; ai2_algo = None; ai2_diff = None
        diff_map = {2: "Easy", 3: "Medium", 4: "Hard"}

        if self.game_mode == 'ai_vs_ai':
            ai1_algo = self.m2m_red_algo; ai1_diff = "N/A"
            ai2_algo = self.m2m_blue_algo; ai2_diff = "N/A"
        else:
            ai2_algo = self.selected_algorithm
            ai2_diff = diff_map.get(self.ai_difficulty, "Medium")

        winner_text = f"Team {self.winner}" if self.winner is not None else "Draw"
        
        battle_data = (
            datetime.datetime.now().isoformat(), 
            p1_type, p2_type, 
            ai1_algo, ai1_diff, 
            ai2_algo, ai2_diff, 
            winner_text, 
            self.board.move_count,
            None, None
        )
        database.add_battle_record(battle_data)

    def update_logic(self):
        """Handles game logic updates, AI turns, and win conditions."""
        if self.game_state != "playing" or self.ai_thinking: return
        
        # --- Human Turn Logic (Auto-Help) ---
        if self.players.get(self.board.turn) == "human":
            self.ai_panel.update(
                {
                    "status": "Waiting for human move",
                    "team": self.board.turn,
                    "algorithm": "Human",
                    "budget": "Click a highlighted square",
                }
            )
            if time.time() - self.last_action_time > self.auto_play_threshold:
                print("Auto-Play Activated!")
                help_move = strategy.move(self.board, depth=2)
                if help_move:
                    self.board.move(self.board.piece_on(help_move[0]), help_move[1])
                    self.play_sound('move')
                    self.last_action_time = time.time()
                    winner = self.board.check_winner()
                    if winner is not None:
                        self.game_state = "game_over"; self.winner = winner
                        self.play_sound('win'); self.record_game_result()
            return 

        # --- Win Condition Check ---
        winner = self.board.check_winner()
        if winner is not None:
            self.game_state = "game_over"; self.winner = winner
            sound = 'win' if self.players.get(self.winner) == "human" else 'lose'
            self.play_sound(sound); self.record_game_result(); return
            
        # Draw Condition (Max Steps)
        if self.board.move_count >= 200:
            self.game_state = "game_over"; self.winner = None
            self.play_sound('lose'); self.record_game_result(); return

        # --- AI Turn Logic ---
        if self.players.get(self.board.turn) == "ai":
            self.ai_thinking = True
            ai_team = self.board.turn
            current_algo = self.selected_algorithm
            if self.game_mode == 'ai_vs_ai':
                current_algo = self.m2m_red_algo if ai_team == 1 else self.m2m_blue_algo

            depth = None
            simulations = None
            if current_algo == 'negamax':
                depth = {2: 1, 3: 2, 4: 3}.get(self.ai_difficulty, 2) if self.game_mode == 'vs_ai' else 2
                budget_text = f"Search depth: {depth}"
            elif current_algo == 'mcts':
                simulations = {2: 500, 3: 1000, 4: 2000}.get(self.ai_difficulty, 600) if self.game_mode == 'vs_ai' else 600
                budget_text = f"Simulation budget: {simulations}"
            else:
                budget_text = "Q-table lookup + MCTS fallback"

            algo_display = current_algo.upper()
            team_display = "Red" if ai_team == 1 else "Blue"
            self.ai_panel.update(
                {
                    "status": "Thinking…",
                    "team": ai_team,
                    "algorithm": algo_display,
                    "budget": budget_text,
                }
            )
            pygame.display.set_caption(f"AI Battle: {team_display} ({algo_display}) is thinking...")
            self.render_graphics(pygame.mouse.get_pos())
            pygame.display.flip()
            pygame.time.wait(100)

            try:
                decision_started = time.perf_counter()
                if current_algo == 'negamax':
                    ai_move = strategy.move(self.board, depth)
                elif current_algo == 'mcts':
                    ai_move = strategy.mcts_move(self.board, simulations)
                else:
                    ai_move = strategy.rl_move(self.board)
                decision_seconds = time.perf_counter() - decision_started
                self.ai_panel.update(
                    {
                        "status": "Decision complete" if ai_move else "No move returned",
                        "last_seconds": decision_seconds,
                    }
                )

                if ai_move:
                    self.board.move(self.board.piece_on(ai_move[0]), ai_move[1])
                    self.play_sound('move')

                winner_after_ai = self.board.check_winner()
                if winner_after_ai is not None:
                    self.game_state = "game_over"; self.winner = winner_after_ai
                    sound = 'win' if self.players.get(self.winner) == "human" else 'lose'
                    self.play_sound(sound); self.record_game_result()
                elif self.board.move_count >= 200:
                    self.game_state = "game_over"; self.winner = None
                    self.play_sound('lose'); self.record_game_result()
            except Exception as error:
                self.ai_panel.update({"status": f"AI error: {error}", "last_seconds": None})
                print(f"AI move failed: {error}")
            finally:
                pygame.display.set_caption("AI Animal Chess - Ultimate Edition")
                self.ai_thinking = False

    def draw_terrain(self):
        """Draws static board elements (Dens, Traps)."""
        if 'den_left' in self.terrain_images:
            cx, cy = self.grid_to_pixel_center((0, 3))
            self.screen.blit(self.terrain_images['den_left'], self.terrain_images['den_left'].get_rect(center=(cx, cy)))
        if 'trap_left' in self.terrain_images:
            for pos in [(0, 2), (0, 4), (1, 3)]:
                cx, cy = self.grid_to_pixel_center(pos)
                self.screen.blit(self.terrain_images['trap_left'], self.terrain_images['trap_left'].get_rect(center=(cx, cy)))
        if 'den_right' in self.terrain_images:
            cx, cy = self.grid_to_pixel_center((8, 3))
            self.screen.blit(self.terrain_images['den_right'], self.terrain_images['den_right'].get_rect(center=(cx, cy)))
        if 'trap_right' in self.terrain_images:
            for pos in [(8, 2), (8, 4), (7, 3)]:
                cx, cy = self.grid_to_pixel_center(pos)
                self.screen.blit(self.terrain_images['trap_right'], self.terrain_images['trap_right'].get_rect(center=(cx, cy)))

    def draw_text_with_outline(self, text, font, text_col, outline_col, pos):
        """Draws text with a thick outline for better visibility."""
        for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2), (0, -2), (0, 2), (-2, 0), (2, 0)]:
            outline_surf = font.render(text, True, outline_col)
            outline_rect = outline_surf.get_rect(center=(pos[0]+dx, pos[1]+dy))
            self.screen.blit(outline_surf, outline_rect)
        
        text_surf = font.render(text, True, text_col)
        text_rect = text_surf.get_rect(center=pos)
        self.screen.blit(text_surf, text_rect)

    def draw_dashboard_panel(self, rect: pygame.Rect, color=(19, 64, 83)):
        """Draw a consistent semi-transparent panel for dashboards and telemetry."""
        panel_surface = pygame.Surface(rect.size, pygame.SRCALPHA)
        panel_surface.fill((*color, 224))
        self.screen.blit(panel_surface, rect.topleft)
        pygame.draw.rect(self.screen, (186, 245, 255), rect, width=3, border_radius=18)

    def draw_ai_thinking_panel(self):
        """Show the active agent, budget, and measured decision timing."""
        panel = pygame.Rect(42, 220, 430, 275)
        self.draw_dashboard_panel(panel, (18, 59, 78))
        title = self.panel_font.render("AI THINKING PANEL", True, (145, 245, 255))
        self.screen.blit(title, (panel.left + 24, panel.top + 20))

        team = self.ai_panel["team"]
        team_text = "Red" if team == 1 else "Blue" if team == 0 else "—"
        last_seconds = self.ai_panel["last_seconds"]
        lines = [
            f"Status: {self.ai_panel['status']}",
            f"Turn: {team_text}",
            f"Agent: {self.ai_panel['algorithm']}",
            str(self.ai_panel["budget"]),
            f"Last decision: {last_seconds:.3f}s" if last_seconds is not None else "Last decision: —",
        ]
        for index, line in enumerate(lines):
            color = (255, 242, 139) if index == 0 and self.ai_thinking else (244, 253, 255)
            line_surface = self.panel_font.render(line, True, color)
            self.screen.blit(line_surface, (panel.left + 24, panel.top + 72 + index * 38))

    def render_graphics(self, mouse_pos):
        """Main rendering loop."""
        # --- RENDER MENUS ---
        if self.game_state in ['start_menu', 'algorithm_select', 'difficulty_select', 'select_red_ai', 'select_blue_ai']:
            self.screen.blit(self.menu_bg_scaled, (0, 0))
            
            # Title
            title_scale = 0.6 * UI_SCALE
            title_image_scaled = pygame.transform.scale(self.ui_images['title'], (int(self.ui_images['title'].get_width() * title_scale), int(self.ui_images['title'].get_height() * title_scale)))
            self.screen.blit(title_image_scaled, title_image_scaled.get_rect(centerx=WINDOW_WIDTH / 2, top=80 * UI_SCALE))
            
            # Custom Text Rendering
            base_y = WINDOW_HEIGHT/2 + 40*UI_SCALE
            
            if self.game_state == 'select_red_ai' or self.game_state == 'select_blue_ai':
                part1 = "Select Algorithm for "
                part2 = "RED (First)" if self.game_state == 'select_red_ai' else "BLUE (Second)"
                
                col1 = (255, 255, 255) # White
                out1 = (0, 0, 0)       # Black outline
                
                col2 = (255, 0, 0) if self.game_state == 'select_red_ai' else (0, 100, 255) # Red or Blue
                out2 = (255, 255, 255) # White outline

                # Calculate centered layout
                w1, h1 = self.title_font.size(part1)
                w2, h2 = self.title_font.size(part2)
                total_w = w1 + w2
                start_x = (WINDOW_WIDTH - total_w) / 2
                
                # Draw parts
                self.draw_text_with_outline(part1, self.title_font, col1, out1, (start_x + w1/2, base_y))
                self.draw_text_with_outline(part2, self.title_font, col2, out2, (start_x + w1 + w2/2, base_y))

            elif self.game_state == 'algorithm_select':
                self.draw_text_with_outline("Choose Your Opponent", self.title_font, (255,255,255), (0,0,0), (WINDOW_WIDTH/2, base_y))

            # Render Buttons
            current_buttons = self.buttons.get(self.game_state, [])
            for button in current_buttons: 
                button.check_hover(mouse_pos)
                btn_rect = button.draw(self.screen) 
                
                # Render Selection Checkmark
                should_check = False
                if self.game_state == 'algorithm_select':
                    if button == self.buttons['algorithm_select'][0] and self.selected_algorithm == 'negamax': should_check = True
                    elif button == self.buttons['algorithm_select'][1] and self.selected_algorithm == 'mcts': should_check = True
                    elif button == self.buttons['algorithm_select'][2] and self.selected_algorithm == 'rl': should_check = True
                elif self.game_state == 'difficulty_select':
                    if button == self.buttons['difficulty_select'][0] and self.ai_difficulty == 2: should_check = True
                    elif button == self.buttons['difficulty_select'][1] and self.ai_difficulty == 3: should_check = True
                    elif button == self.buttons['difficulty_select'][2] and self.ai_difficulty == 4: should_check = True
                elif self.game_state == 'select_red_ai':
                    if button == self.buttons['select_red_ai'][0] and self.m2m_red_algo == 'negamax': should_check = True
                    elif button == self.buttons['select_red_ai'][1] and self.m2m_red_algo == 'mcts': should_check = True
                    elif button == self.buttons['select_red_ai'][2] and self.m2m_red_algo == 'rl': should_check = True
                elif self.game_state == 'select_blue_ai':
                    if button == self.buttons['select_blue_ai'][0] and self.m2m_blue_algo == 'negamax': should_check = True
                    elif button == self.buttons['select_blue_ai'][1] and self.m2m_blue_algo == 'mcts': should_check = True
                    elif button == self.buttons['select_blue_ai'][2] and self.m2m_blue_algo == 'rl': should_check = True
                
                if should_check:
                    cx, cy = btn_rect.bottomright
                    check_rect = self.checkmark_img.get_rect(bottomright=(cx, cy))
                    self.screen.blit(self.checkmark_img, check_rect)

        # --- RENDER GAME BOARD ---
        elif self.game_state in ['playing', 'game_over']:
            self.screen.blit(self.board_image, (0, 0))
            if self.game_state == "playing": 
                self.draw_terrain()
                self.draw_highlights()
            if self.game_state == "game_over": 
                self.draw_terrain()
                
            self.draw_pieces()
            
            # Buttons
            for button in self.buttons.get('playing', []): 
                button.check_hover(mouse_pos)
                button.draw(self.screen)

            if self.game_state == "playing":
                self.draw_ai_thinking_panel()
                self.draw_in_game_help()
             
            if self.game_state == "game_over": 
                self.draw_game_over_screen(mouse_pos)
                
        pygame.display.flip()

    def draw_in_game_help(self):
        """Draw shortcut guidance and the optional controls overlay."""
        hint = f"F1: Controls   U: Undo round   Moves: {self.board.move_count}/200"
        hint_surface = self.help_font.render(hint, True, (255, 255, 255))
        hint_rect = hint_surface.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT - 28 * UI_SCALE))
        hint_background = hint_rect.inflate(24, 12)
        pygame.draw.rect(self.screen, (0, 0, 0), hint_background, border_radius=8)
        self.screen.blit(hint_surface, hint_rect)

        if self.status_message and time.time() <= self.status_message_until:
            status_surface = self.help_font.render(self.status_message, True, (255, 245, 150))
            status_rect = status_surface.get_rect(center=(WINDOW_WIDTH / 2, 94 * UI_SCALE))
            status_background = status_rect.inflate(24, 12)
            pygame.draw.rect(self.screen, (0, 0, 0), status_background, border_radius=8)
            self.screen.blit(status_surface, status_rect)

        if not self.show_help:
            return

        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        panel = pygame.Rect(WINDOW_WIDTH * 0.2, WINDOW_HEIGHT * 0.22, WINDOW_WIDTH * 0.6, WINDOW_HEIGHT * 0.52)
        pygame.draw.rect(self.screen, (28, 66, 82), panel, border_radius=24)
        pygame.draw.rect(self.screen, (180, 245, 255), panel, width=4, border_radius=24)

        title = self.title_font.render("How to Play", True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(WINDOW_WIDTH / 2, panel.top + 58 * UI_SCALE)))
        source_lines = [
            "Click one of your pieces, then click a highlighted square.",
            "Reach the opponent den, capture every piece, or leave no legal move to win.",
            "Only the rat enters water; lions and tigers jump a clear river.",
            "U undoes the latest completed Human vs AI round.",
            "F1 closes this help panel.",
        ]
        lines = []
        max_width = panel.width - 80 * UI_SCALE
        for source_line in source_lines:
            current_line = ""
            for word in source_line.split():
                candidate = f"{current_line} {word}".strip()
                if current_line and self.help_font.size(candidate)[0] > max_width:
                    lines.append(current_line)
                    current_line = word
                else:
                    current_line = candidate
            if current_line:
                lines.append(current_line)

        start_y = panel.top + 115 * UI_SCALE
        for index, line in enumerate(lines):
            line_surface = self.help_font.render(line, True, (240, 250, 255))
            self.screen.blit(line_surface, line_surface.get_rect(center=(WINDOW_WIDTH / 2, start_y + index * 34 * UI_SCALE)))

    # --- FIX: Re-add the missing method ---
    def draw_game_over_screen(self, mouse_pos):
        """Draws the transparent overlay and final message."""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        if self.winner == 1: 
            text = "Red Team Wins!"
            color = (255, 50, 50)
        elif self.winner == 0: 
            text = "Blue Team Wins!"
            color = (50, 150, 255)
        else: 
            text = "Game Over"
            color = (255, 255, 255)
            
        text_surface = self.game_over_font.render(text, True, color)
        self.screen.blit(text_surface, text_surface.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - (50 * UI_SCALE))))
        
        for button in self.buttons['game_over']: 
            button.check_hover(mouse_pos)
            button.draw(self.screen)

    def pixel_to_grid(self, pixel_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """Converts screen coordinates to grid coordinates."""
        pixel_x, pixel_y = pixel_pos
        if not (BOARD_OFFSET_X < pixel_x < BOARD_OFFSET_X + BOARD_PIXEL_WIDTH and BOARD_OFFSET_Y < pixel_y < BOARD_OFFSET_Y + BOARD_PIXEL_HEIGHT): 
            return None
        return (int((pixel_x - BOARD_OFFSET_X) / CELL_WIDTH), int((pixel_y - BOARD_OFFSET_Y) / CELL_HEIGHT))

    def grid_to_pixel_center(self, grid_pos: Tuple[int, int]) -> Tuple[int, int]:
        """Converts grid coordinates to screen center coordinates."""
        return (GRID_START_X + grid_pos[0] * CELL_WIDTH, GRID_START_Y + grid_pos[1] * CELL_HEIGHT)

    def draw_pieces(self):
        """Renders all pieces on the board."""
        for piece in self.board.all_pieces()[2]: # Index 2 is all pieces
            # Map English internal name to English key for image lookup
            key = f"{piece.team}-{piece.name}"
            image = self.piece_images.get(key)
            if not image: continue
            cx, cy = self.grid_to_pixel_center(piece.pos)
            self.screen.blit(image, image.get_rect(center=(cx, cy)))

    def draw_highlights(self):
        """Renders selection and valid move highlights."""
        if self.board.piece_picked:
            # Highlight valid moves
            for move in self.board.piece_picked.get_passable_area(self.board):
                cx, cy = self.grid_to_pixel_center(move)
                self.screen.blit(self.move_highlight, self.move_highlight.get_rect(center=(cx, cy)))
            # Highlight selected piece
            cx, cy = self.grid_to_pixel_center(self.board.piece_picked.pos)
            self.screen.blit(self.selection_highlight, self.selection_highlight.get_rect(center=(cx, cy)))

if __name__ == '__main__': 
    game = Game()
    game.run()
