import pygame
import random
import math   
WIDTH, HEIGHT = 800, 600
FPS = 80

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Pig")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("Arial", 28)
HEART_FONT = pygame.font.SysFont("Arial", 40)

# Colores
PIG_COLOR = (255, 182, 193)
ENEMY_COLORS = {"carrot": (255, 165, 0), "tomato": (255, 0, 0), "lettuce": (0, 255, 0)}
HORSE_COLOR = (150, 75, 0)
LASER_COLOR = (255, 0, 50)
ENEMY_LASER_COLOR = (255, 80, 80)
BOMB_COLOR = (255, 200, 0)

# -----------------------------------
# CLASES
# -----------------------------------

class Pig:
    def __init__(self):    
        self.x = WIDTH // 2
        self.y = HEIGHT -80
        self.speed = 9
        self.size = 50
        self.cooldown = 0
        self.bomb_cooldown = 0
        self.lives = 3
        self.score = 0

    def draw(self):
        pygame.draw.rect(screen, PIG_COLOR, (self.x, self.y, self.size, self.size))

    def move(self, keys):
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.x -= self.speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.x += self.speed
        self.x = max(0, min(WIDTH - self.size, self.x))

    def shoot(self, shots):
        if self.cooldown <= 0:
            shots.append(["laser", self.x + self.size // 2, self.y])
            self.cooldown = 5

    def drop_bomb(self, bombs):
        if self.bomb_cooldown <= 0:
            bombs.append([self.x + self.size // 2, self.y + 20, 25])  # [x,y,radius]
            self.bomb_cooldown = 120

class Enemy:
    def __init__(self, x, y, kind, level):
        self.x = x
        self.y = y
        self.kind = kind
        self.size = 40
        self.direction = 1
        self.level = level
        base_rate = 180
        self.shoot_timer = random.randint(base_rate, base_rate + 60)

    def draw(self):
        pygame.draw.rect(screen, ENEMY_COLORS[self.kind], (self.x, self.y, self.size, self.size))

    def update(self, enemy_shots):
        self.x += 2 * self.direction
        if self.x <= 0 or self.x >= WIDTH - self.size:
            self.direction *= -1
            self.y += 25

        self.shoot_timer -= 1
        if self.shoot_timer <= 0:
            enemy_shots.append([self.x + self.size//2, self.y + self.size, "down"])
            new_rate = max(40, 180 - (self.level * 25))
            self.shoot_timer = random.randint(new_rate, new_rate + 40)

class BossHorse:
    def __init__(self):
        self.x = WIDTH // 2 - 100
        self.y = 80
        self.size = 200
        self.health = 25
        self.cooldown = 80

    def draw(self):
        pygame.draw.rect(screen, HORSE_COLOR, (self.x, self.y, self.size, self.size))

    def update(self, enemy_shots):
        self.x += math.sin(pygame.time.get_ticks() * 0.002) * 3
        self.cooldown -= 1
        if self.cooldown <= 0:
            enemy_shots.append([self.x + self.size//2, self.y + self.size, "down"])
            self.cooldown = 50

# -----------------------------------
# CREAR OLA DE ENEMIGOS
# -----------------------------------

def create_wave(level):
    enemies = []
    rows = 3 + level
    cols = 6
    vegs = ["carrot", "tomato", "lettuce"]
    for r in range(rows):
        for c in range(cols):
            kind = random.choice(vegs)
            enemies.append(Enemy(80 + c * 90, 50 + r * 60, kind, level))
    return enemies

# -----------------------------------
# GAME LOOP
# -----------------------------------

def main():
    running = True
    level = 1
    pig = Pig()
    shots = []
    bombs = []
    enemy_shots = []
    enemies = create_wave(level)
    boss = None

    while running:
        clock.tick(FPS)
        screen.fill((0,0,0))
        keys = pygame.key.get_pressed()

        # Eventos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    pig.shoot(shots)
                if event.key in (pygame.K_c, pygame.K_LSHIFT, pygame.K_RSHIFT):
                    pig.drop_bomb(bombs)

        # Jugador
        pig.move(keys)
        if pig.cooldown > 0: pig.cooldown -= 1
        if pig.bomb_cooldown > 0: pig.bomb_cooldown -= 1
        pig.draw()

        # Disparos del jugador
        for s in shots[:]:
            if s[0] == "laser":
                s[2] -= 8
                pygame.draw.circle(screen, LASER_COLOR, (s[1], s[2]), 5)
                if s[2] < 0:
                    shots.remove(s)

        # -----------------------------------
        # BOMBAS INDESTRUCTIBLES
        # -----------------------------------
        for b in bombs[:]:
            b[1] -= 4  # suben
            pygame.draw.circle(screen, BOMB_COLOR, (b[0], b[1]), b[2])

            # matar enemigos que toque
            for e in enemies[:]:
                if (e.x < b[0] < e.x + e.size) and (e.y < b[1] < e.y + e.size):
                    enemies.remove(e)
                    pig.score += 10

            # si sale de pantalla, se borra
            if b[1] < -20:
                bombs.remove(b)

        # Enemigos y Boss
        if boss is None:
            for e in enemies[:]:
                e.update(enemy_shots)
                e.draw()
                # colisión con láser
                for s in shots[:]:
                    if e.x < s[1] < e.x + e.size and e.y < s[2] < e.y + e.size:
                        enemies.remove(e)
                        shots.remove(s)
                        pig.score += 10

            if len(enemies) == 0:
                if level == 3:
                    boss = BossHorse()
                else:
                    level += 1
                    enemies = create_wave(level)

        else:
            boss.update(enemy_shots)
            boss.draw()

            for s in shots[:]:
                if boss.x < s[1] < boss.x + boss.size and boss.y < s[2] < boss.y + boss.size:
                    boss.health -= 1
                    shots.remove(s)
                    pig.score += 20
            if boss.health <= 0:
                print("¡GANASTE!")
                running = False

        # Disparos enemigos
        for es in enemy_shots[:]:
            if es[2] == "down":
                pygame.draw.rect(screen, ENEMY_LASER_COLOR, (es[0], es[1], 4, 15))
                es[1] += 6

                if pig.x < es[0] < pig.x + pig.size and pig.y < es[1] < pig.y + pig.size:
                    pig.lives -= 1
                    enemy_shots.remove(es)
                    if pig.lives <= 0:
                        print("GAME OVER")
                        running = False

                if es[1] > HEIGHT:
                    enemy_shots.remove(es)

        # HUD
        hearts = "".join(["V" if i < pig.lives else "X" for i in range(3)])
        heart_text = HEART_FONT.render(hearts, True, (255,255,255))
        screen.blit(heart_text, (WIDTH - 200, 10))

        lvl_text = FONT.render(f"Nivel: {level}", True, (255,255,255))
        screen.blit(lvl_text, (10, 10))

        score_text = FONT.render(f"Puntaje: {pig.score}", True, (255,255,255))
        screen.blit(score_text, (10, 40))

        pygame.display.flip()
        

    pygame.quit()

if __name__ == "__main__":
    main()