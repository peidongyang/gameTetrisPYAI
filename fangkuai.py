#!/usr/bin/env python3
"""
俄罗斯方块小游戏 - Tetris Game
"""

import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Constants
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SCREEN_WIDTH = BLOCK_SIZE * GRID_WIDTH + 200
SCREEN_HEIGHT = BLOCK_SIZE * GRID_HEIGHT

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
COLORS = [
    (0, 255, 255),   # I - Cyan
    (0, 0, 255),     # J - Blue
    (255, 165, 0),   # L - Orange
    (255, 255, 0),   # O - Yellow
    (0, 255, 0),     # S - Green
    (128, 0, 128),   # T - Purple
    (255, 0, 0),     # Z - Red
]

# Tetromino shapes
SHAPES = [
    [[1, 1, 1, 1]],                           # I
    [[1, 0, 0], [1, 1, 1]],                   # J
    [[0, 0, 1], [1, 1, 1]],                   # L
    [[1, 1], [1, 1]],                         # O
    [[0, 1, 1], [1, 1, 0]],                   # S
    [[0, 1, 0], [1, 1, 1]],                   # T
    [[1, 1, 0], [0, 1, 1]],                   # Z
]

# Screen setup
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("俄罗斯方块 - Tetris")
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)

class Tetris:
    def __init__(self):
        self.grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines = 0
        self.game_over = False
        self.paused = False
        self.new_piece()

    def new_piece(self):
        self.piece_type = random.randint(0, len(SHAPES) - 1)
        self.piece = [row[:] for row in SHAPES[self.piece_type]]
        self.color = COLORS[self.piece_type]
        self.x = GRID_WIDTH // 2 - len(self.piece[0]) // 2
        self.y = 0

        # Check game over
        if self.collision():
            self.game_over = True

    def collision(self, offset_x=0, offset_y=0, piece=None):
        if piece is None:
            piece = self.piece
        for y, row in enumerate(piece):
            for x, cell in enumerate(row):
                if cell:
                    new_x = self.x + x + offset_x
                    new_y = self.y + y + offset_y
                    if new_x < 0 or new_x >= GRID_WIDTH or new_y >= GRID_HEIGHT:
                        return True
                    if new_y >= 0 and self.grid[new_y][new_x] != BLACK:
                        return True
        return False

    def rotate(self):
        rotated = [[self.piece[y][x] for y in range(len(self.piece))]
                   for x in range(len(self.piece[0]) - 1, -1, -1)]
        if not self.collision(piece=rotated):
            self.piece = rotated

    def lock_piece(self):
        for y, row in enumerate(self.piece):
            for x, cell in enumerate(row):
                if cell:
                    pos_y = self.y + y
                    pos_x = self.x + x
                    if pos_y >= 0:
                        self.grid[pos_y][pos_x] = self.color

        self.clear_lines()
        self.new_piece()

    def clear_lines(self):
        lines_cleared = 0
        y = GRID_HEIGHT - 1
        while y >= 0:
            if all(cell != BLACK for cell in self.grid[y]):
                lines_cleared += 1
                del self.grid[y]
                self.grid.insert(0, [BLACK for _ in range(GRID_WIDTH)])
            else:
                y -= 1

        if lines_cleared > 0:
            self.lines += lines_cleared
            self.score += lines_cleared * 100 * self.level
            self.level = self.lines // 10 + 1

    def move(self, dx):
        if not self.collision(dx, 0):
            self.x += dx

    def drop(self):
        if not self.collision(0, 1):
            self.y += 1
        else:
            self.lock_piece()

    def hard_drop(self):
        while not self.collision(0, 1):
            self.y += 1
        self.lock_piece()

    def draw(self):
        screen.fill(BLACK)

        # Draw grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                pygame.draw.rect(screen, self.grid[y][x],
                               (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1))
                if self.grid[y][x] == BLACK:
                    pygame.draw.rect(screen, GRAY,
                                   (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1), 1)

        # Draw current piece
        for y, row in enumerate(self.piece):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(screen, self.color,
                                   ((self.x + x) * BLOCK_SIZE, (self.y + y) * BLOCK_SIZE,
                                    BLOCK_SIZE - 1, BLOCK_SIZE - 1))

        # Draw sidebar
        sidebar_x = GRID_WIDTH * BLOCK_SIZE + 10

        # Score
        score_text = font.render(f"得分: {self.score}", True, WHITE)
        screen.blit(score_text, (sidebar_x, 50))

        # Level
        level_text = font.render(f"等级: {self.level}", True, WHITE)
        screen.blit(level_text, (sidebar_x, 100))

        # Lines
        lines_text = font.render(f"行数: {self.lines}", True, WHITE)
        screen.blit(lines_text, (sidebar_x, 150))

        # Controls
        controls = [
            "操作说明:",
            "← → 移动",
            "↓ 软降",
            "↑ 旋转",
            "空格 硬降",
            "P 暂停",
            "R 重新开始"
        ]
        for i, ctrl in enumerate(controls):
            text = small_font.render(ctrl, True, GRAY)
            screen.blit(text, (sidebar_x, 220 + i * 25))

        # Game over
        if self.game_over:
            game_over_text = font.render("游戏结束!", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(center=(GRID_WIDTH * BLOCK_SIZE // 2, SCREEN_HEIGHT // 2))
            screen.blit(game_over_text, text_rect)
            restart_text = small_font.render("按 R 重新开始", True, WHITE)
            restart_rect = restart_text.get_rect(center=(GRID_WIDTH * BLOCK_SIZE // 2, SCREEN_HEIGHT // 2 + 40))
            screen.blit(restart_text, restart_rect)

        # Paused
        if self.paused and not self.game_over:
            pause_text = font.render("暂停", True, WHITE)
            text_rect = pause_text.get_rect(center=(GRID_WIDTH * BLOCK_SIZE // 2, SCREEN_HEIGHT // 2))
            screen.blit(pause_text, text_rect)

        pygame.display.flip()

def main():
    clock = pygame.time.Clock()
    tetris = Tetris()

    fall_time = 0
    fall_speed = 500

    running = True
    while running:
        fall_time += clock.get_rawtime()
        clock.tick()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if tetris.game_over:
                    if event.key == pygame.K_r:
                        tetris = Tetris()
                        fall_time = 0
                elif tetris.paused:
                    if event.key == pygame.K_p:
                        tetris.paused = False
                else:
                    if event.key == pygame.K_LEFT:
                        tetris.move(-1)
                    elif event.key == pygame.K_RIGHT:
                        tetris.move(1)
                    elif event.key == pygame.K_DOWN:
                        tetris.drop()
                    elif event.key == pygame.K_UP:
                        tetris.rotate()
                    elif event.key == pygame.K_SPACE:
                        tetris.hard_drop()
                    elif event.key == pygame.K_p:
                        tetris.paused = True
                    elif event.key == pygame.K_r:
                        tetris = Tetris()
                        fall_time = 0

        if not tetris.game_over and not tetris.paused:
            fall_speed = max(100, 500 - (tetris.level - 1) * 50)
            if fall_time >= fall_speed:
                tetris.drop()
                fall_time = 0

        tetris.draw()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
