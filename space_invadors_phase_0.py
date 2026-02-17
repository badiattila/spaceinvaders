"""
Minimal Pygame Game Skeleton
- Player and Targets are drawn on screen
- Press Q or Escape to quit
"""
import pygame

# Window size
W, H = 800, 600
FPS = 60

# Colors (R, G, B)
BG = (10, 10, 14)        # dark background
FG = (235, 235, 245)     # light foreground (player)
TARGET = (120, 190, 255) # blue targets
PLAYER_SPEED = 420      # px/sec


class Player:
    def __init__(self):
        # Create a rectangle: (x, y, width, height)
        # Centered horizontally, near bottom of screen
        self.rect = pygame.Rect(W // 2 - 28, H - 60, 56, 18)

    def draw(self, screen):
        # Draw the player body
        pygame.draw.rect(screen, FG, self.rect, border_radius=6)
        # Draw the cannon on top
        cannon = pygame.Rect(self.rect.centerx - 6, self.rect.y - 10, 12, 12)
        pygame.draw.rect(screen, FG, cannon, border_radius=4)

    def update(self, dt, keys):  # dt is time elapsed since last frame in seconds, keys is the current keyboard state
        vx = 0  # horizontal movement direction: -1 for left, +1 for right, 0 for none
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  # left key
            vx -= 1  # move left
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            vx += 1  # move right
        self.rect.x += int(vx * PLAYER_SPEED * dt)  # move player horizontally
        #  Player's left edge can't exceed 724, so the right edge stops at x=780 (20px margin from right edge)
        self.rect.x = max(20, min(W - 20 - self.rect.w, self.rect.x))  # keep player within screen bounds


class Targets:
    def __init__(self):
        self.targets = []
        self._create_grid()

    def _create_grid(self):
        cols, rows = 10, 4   # 10 columns, 4 rows
        tw, th = 34, 20      # target width and height
        gx, gy = 16, 14      # gap between targets
        sx, sy = 110, 90     # starting position (top-left)

        for r in range(rows):
            for c in range(cols):
                x = sx + c * (tw + gx)
                y = sy + r * (th + gy)
                self.targets.append(pygame.Rect(x, y, tw, th))

    def draw(self, screen):
        for t in self.targets:
            pygame.draw.rect(screen, TARGET, t, width=2, border_radius=5)


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Game Skeleton")
    clock = pygame.time.Clock()

    # Create game objects
    player = Player()
    targets = Targets()

    # Main game loop
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0  # time elapsed since last frame in seconds

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False

        keys = pygame.key.get_pressed()

        # Update player position based on input
        player.update(dt, keys)

        # Draw everything
        screen.fill(BG)         # clear screen with background color
        player.draw(screen)     # draw player
        targets.draw(screen)    # draw targets
        pygame.display.flip()   # update the display

    pygame.quit()


if __name__ == "__main__":
    main()
