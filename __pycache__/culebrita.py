import pygame
import sys
import random
import math
import colorsys

# Inicialización de Pygame y Sonido
pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()
try:
    pygame.mixer.init()
    SOUND_ENABLED = True
except Exception:
    SOUND_ENABLED = False

# Configuración de Pantalla
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Consola Multi-Juegos 3-en-1 Neon Edition")
clock = pygame.time.Clock()

# Colores y Neones
WHITE = (255, 255, 255)
BLACK = (10, 10, 18)
GRAY = (100, 100, 120)
RED = (255, 60, 100)
BLUE = (0, 180, 255)
GREEN = (50, 255, 150)
YELLOW = (255, 230, 0)
PURPLE = (180, 50, 255)
DARK_BLUE = (15, 15, 40)

# Fuentes
font_large = pygame.font.SysFont("Impact", 55)
font_medium = pygame.font.SysFont("Arial", 28, bold=True)
font_small = pygame.font.SysFont("Arial", 18, bold=True)

# Sistema de Sonido Seguro
_sound_cache = {}

def make_tone(freq=440, duration=100, volume=0.3):
    sample_rate = 44100
    n_samples = int(sample_rate * duration / 1000)
    audio = bytearray()
    max_amplitude = int(32767 * volume)
    for i in range(n_samples):
        value = int(max_amplitude * math.sin(2 * math.pi * freq * i / sample_rate))
        audio += value.to_bytes(2, byteorder="little", signed=True)
    return pygame.mixer.Sound(buffer=bytes(audio))


def hsv_to_rgb(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def play_sound(freq=440, duration=100, volume=0.3):
    if not SOUND_ENABLED:
        return
    key = (freq, duration, volume)
    sound = _sound_cache.get(key)
    if sound is None:
        try:
            sound = make_tone(freq, duration, volume)
            _sound_cache[key] = sound
        except Exception:
            return
    try:
        sound.play()
    except Exception:
        pass

# Generador de Fondos Coloridos (Gradientes por Código)
def draw_gradient_bg(color1, color2):
    for y in range(HEIGHT):
        # Interpola los colores verticalmente
        progress = y / HEIGHT
        r = int(color1[0] + (color2[0] - color1[0]) * progress)
        g = int(color1[1] + (color2[1] - color1[1]) * progress)
        b = int(color1[2] + (color2[2] - color1[2]) * progress)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

# ==========================================
# CLASE PRINCIPAL DE CONTROL DE ESTADOS
# ==========================================
class GameManager:
    def __init__(self):
        self.state = "MENU"
        self.level = 1
        self.paused = False
        self.pong_level = 1
        self.pong_hit_count = 0
        self.space_level = 1
        
        # Partículas decorativas para el fondo del Menú y Espacio
        self.stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3)] for _ in range(80)]
        self.menu_hue = 0

        # Inicializar juegos
        self.reset_pong()
        self.reset_tictactoe()
        self.reset_space()

    def reset_pong(self):
        self.pong_p1 = pygame.Rect(50, HEIGHT//2 - 60, 18, 120)
        self.pong_ai = pygame.Rect(WIDTH - 68, HEIGHT//2 - 60, 18, 120)
        self.pong_ball = pygame.Rect(WIDTH//2 - 10, HEIGHT//2 - 10, 20, 20)
        self.pong_level = 1
        self.pong_hit_count = 0
        self.pong_ball_speed = [5, 5]
        self.pong_score = [0, 0]

    def reset_tictactoe(self):
        self.ttt_board = [None] * 9
        self.ttt_player = "X"
        self.ttt_winner = None
        self.ttt_tie = False
        self.ttt_sound_done = False

    def reset_space(self):
        block = 20
        start_x = WIDTH // 2 // block * block
        start_y = HEIGHT // 2 // block * block
        self.space_snake = [pygame.Rect(start_x, start_y, block, block),
                            pygame.Rect(start_x - block, start_y, block, block),
                            pygame.Rect(start_x - block * 2, start_y, block, block)]
        self.space_direction = (1, 0)
        self.space_move_delay = 10
        self.space_move_timer = 0
        self.space_food = pygame.Rect(random.randint(0, (WIDTH // block) - 1) * block,
                                      random.randint(3, (HEIGHT // block) - 2) * block,
                                      block, block)
        self.space_score = 0
        self.space_level = 1
        self.space_game_over = False
        self.space_stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3), random.randint(1, 3)] for _ in range(50)]

    def update(self):
        if self.state == "MENU":
            self.update_menu()
        elif self.state == "PONG":
            self.update_pong()
        elif self.state == "TIC_TAC_TOE":
            self.update_tictactoe()
        elif self.state == "SPACE":
            self.update_space()

    def update_menu(self):
        for star in self.stars:
            star[1] += star[2]
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)
                star[1] = -5
        self.menu_hue = (self.menu_hue + 0.8) % 360

    def draw_menu_bg(self):
        color1 = hsv_to_rgb((self.menu_hue / 360) % 1, 0.85, 0.85)
        color2 = hsv_to_rgb(((self.menu_hue + 90) / 360) % 1, 0.95, 0.95)
        draw_gradient_bg(color1, color2)
        for i, star in enumerate(self.stars):
            shade = 220 + (i % 2) * 15
            pygame.draw.circle(screen, (shade, 255, 255), (star[0], star[1]), star[2] + 1)
        for angle in range(0, 360, 36):
            x = WIDTH // 2 + int(math.cos(math.radians(angle + self.menu_hue * 2)) * 260)
            y = 100 + int(math.sin(math.radians(angle + self.menu_hue * 2)) * 40)
            pygame.draw.circle(screen, hsv_to_rgb(((self.menu_hue + angle) / 360) % 1, 0.9, 0.95), (x, y), 3)
        pygame.draw.circle(screen, (255, 255, 255), (WIDTH // 2, 100), 70, 2)
        pygame.draw.circle(screen, (255, 255, 255), (WIDTH // 2, 100), 100, 1)

    def ttt_check_winner(self, board):
        lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6)
        ]
        for a, b, c in lines:
            if board[a] and board[a] == board[b] == board[c]:
                return board[a]
        return None

    def ttt_minimax(self, board, is_maximizing):
        winner = self.ttt_check_winner(board)
        if winner == "O":
            return 1
        elif winner == "X":
            return -1
        elif all(cell is not None for cell in board):
            return 0

        if is_maximizing:
            best_score = -999
            for i, cell in enumerate(board):
                if cell is None:
                    board[i] = "O"
                    score = self.ttt_minimax(board, False)
                    board[i] = None
                    best_score = max(best_score, score)
            return best_score
        else:
            best_score = 999
            for i, cell in enumerate(board):
                if cell is None:
                    board[i] = "X"
                    score = self.ttt_minimax(board, True)
                    board[i] = None
                    best_score = min(best_score, score)
            return best_score

    def ai_tictactoe_move(self):
        if self.ttt_winner or self.ttt_tie:
            return
        best_move = None
        best_score = -999
        for i, cell in enumerate(self.ttt_board):
            if cell is None:
                self.ttt_board[i] = "O"
                score = self.ttt_minimax(self.ttt_board, False)
                self.ttt_board[i] = None
                if score > best_score:
                    best_score = score
                    best_move = i
        if best_move is not None:
            self.ttt_board[best_move] = "O"
            self.ttt_player = "X"
            self.update_tictactoe()
            play_sound(720, 90, 0.25)

    def update_pong(self):
        self.pong_ball.x += self.pong_ball_speed[0]
        self.pong_ball.y += self.pong_ball_speed[1]

        if self.pong_ball.top <= 0 or self.pong_ball.bottom >= HEIGHT:
            self.pong_ball_speed[1] *= -1
            play_sound(520, 60, 0.2)

        if self.pong_ball.colliderect(self.pong_p1) or self.pong_ball.colliderect(self.pong_ai):
            self.pong_ball_speed[0] *= -1
            self.pong_hit_count += 1
            self.pong_level = 1 + self.pong_hit_count // 5
            speed = 5 + self.pong_level
            self.pong_ball_speed[0] = math.copysign(speed, self.pong_ball_speed[0])
            self.pong_ball_speed[1] = math.copysign(speed, self.pong_ball_speed[1])
            play_sound(880, 50, 0.25)

        if self.pong_ball.left <= 0:
            self.pong_score[1] += 1
            self.pong_ball.center = (WIDTH // 2, HEIGHT // 2)
            self.pong_hit_count = 0
            self.pong_level = 1
            play_sound(220, 120, 0.4)
        elif self.pong_ball.right >= WIDTH:
            self.pong_score[0] += 1
            self.pong_ball.center = (WIDTH // 2, HEIGHT // 2)
            self.pong_hit_count = 0
            self.pong_level = 1
            play_sound(330, 120, 0.4)

        if self.pong_ai.centery < self.pong_ball.centery:
            self.pong_ai.y += 5
        else:
            self.pong_ai.y -= 5

        self.pong_ai.y = max(0, min(HEIGHT - self.pong_ai.height, self.pong_ai.y))

    def update_tictactoe(self):
        if self.ttt_winner or self.ttt_tie:
            return

        lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6)
        ]

        for a, b, c in lines:
            if self.ttt_board[a] and self.ttt_board[a] == self.ttt_board[b] == self.ttt_board[c]:
                self.ttt_winner = self.ttt_board[a]
                if not self.ttt_sound_done:
                    play_sound(900, 140, 0.4)
                    self.ttt_sound_done = True
                return

        if all(cell is not None for cell in self.ttt_board):
            self.ttt_tie = True
            if not self.ttt_sound_done:
                play_sound(440, 140, 0.35)
                self.ttt_sound_done = True

    def update_space(self):
        for star in self.space_stars:
            star[1] += star[3]
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)
                star[1] = 0

        if self.space_game_over:
            return

        self.space_move_timer += 1
        if self.space_move_timer < self.space_move_delay:
            return
        self.space_move_timer = 0

        head = self.space_snake[0].copy()
        head.x += self.space_direction[0] * self.space_snake[0].width
        head.y += self.space_direction[1] * self.space_snake[0].height

        if head.left < 0 or head.right > WIDTH or head.top < 0 or head.bottom > HEIGHT:
            play_sound(140, 200, 0.4)
            self.space_game_over = True
            return

        for segment in self.space_snake:
            if head.colliderect(segment):
                play_sound(140, 200, 0.4)
                self.space_game_over = True
                return

        self.space_snake.insert(0, head)

        if head.colliderect(self.space_food):
            self.space_score += 10
            play_sound(700, 120, 0.35)
            self.space_food = pygame.Rect(random.randint(0, (WIDTH // head.width) - 1) * head.width,
                                          random.randint(0, (HEIGHT // head.height) - 1) * head.height,
                                          head.width, head.height)
            if self.space_food.colliderect(head) or any(self.space_food.colliderect(seg) for seg in self.space_snake):
                self.space_food.x = random.randint(0, (WIDTH // head.width) - 1) * head.width
                self.space_food.y = random.randint(0, (HEIGHT // head.height) - 1) * head.height
            self.update_space_level()
        else:
            self.space_snake.pop()

    def update_space_level(self):
        target_level = 1 + self.space_score // 50
        if target_level > self.space_level:
            self.space_level = target_level
            self.space_move_delay = max(4, 10 - self.space_level)
            play_sound(1000, 100, 0.3)
            play_sound(850, 80, 0.2)

    def handle_event(self, event):
        if self.state == "MENU":
            self.handle_menu_event(event)
        elif self.state == "PONG":
            self.handle_pong_event(event)
        elif self.state == "TIC_TAC_TOE":
            self.handle_tictactoe_event(event)
        elif self.state == "SPACE":
            self.handle_space_event(event)

    def handle_menu_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.state = "PONG"
                self.reset_pong()
                play_sound(780, 100, 0.25)
            elif event.key == pygame.K_2:
                self.state = "TIC_TAC_TOE"
                self.reset_tictactoe()
                play_sound(780, 100, 0.25)
            elif event.key == pygame.K_3:
                self.state = "SPACE"
                self.reset_space()
                play_sound(780, 100, 0.25)

    def handle_pong_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = "MENU"
            elif event.key == pygame.K_r:
                self.reset_pong()

    def handle_tictactoe_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = "MENU"
            elif event.key == pygame.K_r:
                self.reset_tictactoe()
                play_sound(420, 100, 0.25)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.ttt_player == "X":
            if not self.ttt_winner and not self.ttt_tie:
                x, y = event.pos
                if 100 < x < 700 and 120 < y < 620:
                    col = (x - 100) // 200
                    row = (y - 120) // 160
                    index = row * 3 + col
                    if 0 <= index < 9 and self.ttt_board[index] is None:
                        self.ttt_board[index] = "X"
                        self.ttt_player = "O"
                        play_sound(660, 60, 0.2)
                        self.update_tictactoe()
                        if not self.ttt_winner and not self.ttt_tie:
                            self.ai_tictactoe_move()

    def handle_space_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = "MENU"
            elif event.key == pygame.K_r:
                self.reset_space()
                play_sound(420, 100, 0.25)
            elif event.key == pygame.K_UP and self.space_direction != (0, 1):
                self.space_direction = (0, -1)
            elif event.key == pygame.K_DOWN and self.space_direction != (0, -1):
                self.space_direction = (0, 1)
            elif event.key == pygame.K_LEFT and self.space_direction != (1, 0):
                self.space_direction = (-1, 0)
            elif event.key == pygame.K_RIGHT and self.space_direction != (-1, 0):
                self.space_direction = (1, 0)

    def draw(self):
        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "PONG":
            self.draw_pong()
        elif self.state == "TIC_TAC_TOE":
            self.draw_tictactoe()
        elif self.state == "SPACE":
            self.draw_space()

    def draw_menu(self):
        self.draw_menu_bg()

        title = font_large.render("MULTI-JUEGOS NEON", True, YELLOW)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 90)))
        mode_text = font_medium.render("Juega siempre contra la máquina", True, GREEN)
        screen.blit(mode_text, mode_text.get_rect(center=(WIDTH // 2, 150)))

        options = [
            "1 - Pong",
            "2 - Tic Tac Toe",
            "3 - Culebrita",
            "ESC - Cerrar ventana"
        ]
        for idx, text in enumerate(options):
            label = font_medium.render(text, True, WHITE)
            screen.blit(label, (110, 210 + idx * 70))

        hint = font_small.render("Pulsa la tecla del juego para comenzar. R para reiniciar dentro del juego.", True, GRAY)
        screen.blit(hint, (110, 520))

    def draw_pong(self):
        draw_gradient_bg((34, 96, 212), (112, 0, 192))
        pygame.draw.circle(screen, (255, 255, 255), (WIDTH // 2, HEIGHT // 2), 220, 4)
        pygame.draw.circle(screen, (190, 220, 255), (WIDTH // 2, HEIGHT // 2), 180, 1)
        pygame.draw.rect(screen, WHITE, self.pong_p1)
        pygame.draw.rect(screen, WHITE, self.pong_ai)
        pygame.draw.ellipse(screen, RED, self.pong_ball)
        pygame.draw.aaline(screen, (220, 220, 255), (WIDTH // 2, 0), (WIDTH // 2, HEIGHT))

        score = font_large.render(f"{self.pong_score[0]}   -   {self.pong_score[1]}", True, BLUE)
        screen.blit(score, score.get_rect(center=(WIDTH // 2, 60)))

        level_text = font_medium.render(f"Nivel: {self.pong_level}", True, GREEN)
        screen.blit(level_text, (WIDTH - 200, 20))

        controls = font_small.render("ARRIBA/ABAJO para mover, R para reiniciar, ESC para volver", True, GRAY)
        screen.blit(controls, (120, HEIGHT - 40))

        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] and self.pong_p1.top > 0:
            self.pong_p1.y -= 7
        if keys[pygame.K_DOWN] and self.pong_p1.bottom < HEIGHT:
            self.pong_p1.y += 7

    def draw_tictactoe(self):
        draw_gradient_bg((80, 0, 160), (0, 180, 220))
        pygame.draw.rect(screen, (28, 24, 80), (100, 120, 600, 480), border_radius=16)
        pygame.draw.rect(screen, (110, 40, 190), (100, 120, 600, 480), 6, border_radius=16)

        for i in range(1, 3):
            pygame.draw.line(screen, YELLOW, (100 + 200 * i, 120), (100 + 200 * i, 600), 4)
            pygame.draw.line(screen, YELLOW, (100, 120 + 160 * i), (700, 120 + 160 * i), 4)

        for index, value in enumerate(self.ttt_board):
            row = index // 3
            col = index % 3
            center_x = 100 + col * 200 + 100
            center_y = 120 + row * 160 + 80
            if value:
                marker = font_large.render(value, True, YELLOW)
                screen.blit(marker, marker.get_rect(center=(center_x, center_y)))

        status = "Turno: " + self.ttt_player
        if self.ttt_winner:
            status = f"Ganador: {self.ttt_winner}!"
        elif self.ttt_tie:
            status = "Empate"

        screen.blit(font_medium.render(status, True, WHITE), (110, 40))
        screen.blit(font_small.render("Clic en la cuadrícula, R para reiniciar, ESC para volver", True, GRAY), (110, 560))

    def draw_space(self):
        draw_gradient_bg((20, 180, 230), (140, 0, 190))
        for star in self.space_stars:
            pygame.draw.circle(screen, (255, 255, 180), (star[0], star[1]), star[2])

        if self.space_game_over:
            over_text = font_large.render("Game Over", True, RED)
            screen.blit(over_text, over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
            again_text = font_medium.render("Pulsa R para reiniciar", True, WHITE)
            screen.blit(again_text, again_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20)))
        else:
            pygame.draw.rect(screen, GREEN, self.space_food)
            for segment in self.space_snake:
                pygame.draw.rect(screen, BLUE, segment)

        score_label = font_medium.render(f"Puntos: {self.space_score}", True, WHITE)
        level_label = font_medium.render(f"Nivel: {self.space_level}", True, GREEN)
        screen.blit(score_label, (20, 20))
        screen.blit(level_label, (20, 60))
        screen.blit(font_small.render("Flechas para mover, R reinicia, ESC vuelve", True, GRAY), (110, HEIGHT - 40))


game = GameManager()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and game.state == "MENU":
            running = False
        else:
            game.handle_event(event)

    game.update()
    game.draw()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()

