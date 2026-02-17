import pygame

W, H = 800, 600
FPS = 60

BG = (10, 10, 14)
FG = (235, 235, 245)
TARGET = (120, 190, 255)

PLAYER_SPEED = 420      # px/sec
BULLET_SPEED = 650      # px/sec
COOLDOWN = 0.20         # sec


class Player:
    def __init__(self):
        self.rect = pygame.Rect(W // 2 - 28, H - 60, 56, 18)  # centered, 56 wide, 18 tall
        self.cooldown = 0.0  # seconds until next shot can be fired

    def reset(self):
        self.rect.x = W // 2 - self.rect.w // 2  # centered
        self.cooldown = 0.0  # ready to shoot

    def update(self, dt, keys):  # dt is time elapsed since last frame in seconds, keys is the current keyboard state
        vx = 0  # horizontal movement direction: -1 for left, +1 for right, 0 for none
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  # left key
            vx -= 1  # move left
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            vx += 1  # move right
        self.rect.x += int(vx * PLAYER_SPEED * dt)  # move player horizontally
        #  Player's left edge can't exceed 724, so the right edge stops at x=780 (20px margin from right edge)
        self.rect.x = max(20, min(W - 20 - self.rect.w, self.rect.x))  # keep player within screen bounds

        if self.cooldown > 0:
            self.cooldown = max(0.0, self.cooldown - dt)

    def can_shoot(self):
        return self.cooldown <= 0.0

    def shoot(self):
        self.cooldown = COOLDOWN
        return Bullet(self.rect.centerx - 3, self.rect.top - 14)


class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 6, 14)

    def update(self, dt):
        self.rect.y -= int(BULLET_SPEED * dt)

    def offscreen(self):
        return self.rect.bottom < 0


class Targets:
    def __init__(self):
        self.targets = []

    def reset(self):
        self.targets.clear()
        cols, rows = 10, 4  # number of targets horizontally and vertically
        tw, th = 34, 20  # target width and height
        gx, gy = 16, 14  # gap between targets horizontally and vertically
        sx, sy = 110, 90  # starting x and y position for the top-left target
        for r in range(rows):
            for c in range(cols):
                x = sx + c * (tw + gx)  # calculate x position for this target based on column index
                y = sy + r * (th + gy)  # calculate y position for this target based on row index
                self.targets.append(pygame.Rect(x, y, tw, th))  # add target rectangle to the list

    def hit_test(self, bullet_rect):  # check if a bullet hits any target
        for i, t in enumerate(self.targets):  # iterate over targets with index
            if bullet_rect.colliderect(t):  # check if bullet rectangle overlaps with target rectangle
                self.targets.pop(i)  # remove the hit target from the list
                return True
        return False

    def empty(self):  # check if there are no targets left
        return len(self.targets) == 0


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))  # create game window with specified width and height
    pygame.display.set_caption("Minimal Targets (static)")
    clock = pygame.time.Clock()  # create a clock to manage frame rate
    font = pygame.font.SysFont("consolas", 18)  # create a font for displaying text on the screen
    big = pygame.font.SysFont("consolas", 40)  # create a larger font for messages

    player = Player()  # create a player instance
    bullets = []  # list to hold active bullets
    targets = Targets()  # create a targets instance

    score = 0
    paused = False
    win = False

    def reset():
        nonlocal bullets, score, paused, win
        bullets = []
        score = 0
        paused = False
        win = False
        player.reset()
        targets.reset()

    reset()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0  # time elapsed since last frame in seconds

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_r:
                    reset()
                elif event.key == pygame.K_SPACE and (not paused) and (not win):
                    if player.can_shoot():
                        bullets.append(player.shoot())

        keys = pygame.key.get_pressed()

        # Update
        if not paused and not win:
            player.update(dt, keys)

            for b in bullets:
                b.update(dt)

            # collisions + cleanup
            kept = []
            for b in bullets:
                if targets.hit_test(b.rect):
                    score += 10
                elif not b.offscreen():
                    kept.append(b)
            bullets = kept

            if targets.empty():
                win = True

        # Draw
        screen.fill(BG)

        hud = "A/D move  Space shoot  P pause  R restart  Q quit"
        screen.blit(font.render(hud, True, (140, 140, 155)), (16, 14))
        screen.blit(font.render(f"Score: {score}", True, (140, 140, 155)), (16, 36))

        pygame.draw.rect(screen, FG, player.rect, border_radius=6)
        cannon = pygame.Rect(player.rect.centerx - 6, player.rect.y - 10, 12, 12)
        pygame.draw.rect(screen, FG, cannon, border_radius=4)

        for t in targets.targets:
            pygame.draw.rect(screen, TARGET, t, width=2, border_radius=5)

        for b in bullets:
            pygame.draw.rect(screen, FG, b.rect, border_radius=3)

        if paused:
            msg = big.render("PAUSED", True, FG)
            screen.blit(msg, (W // 2 - msg.get_width() // 2, H // 2 - 40))

        if win:
            msg = big.render("CLEARED", True, FG)
            sub = font.render("Press R to restart, Q to quit.", True, (140, 140, 155))
            screen.blit(msg, (W // 2 - msg.get_width() // 2, H // 2 - 60))
            screen.blit(sub, (W // 2 - sub.get_width() // 2, H // 2))

        pygame.display.flip()  # update the display to show the new frame

    pygame.quit()


if __name__ == "__main__":
    main()
