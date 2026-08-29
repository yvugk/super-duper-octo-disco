# -*- coding: utf-8 -*-
import pygame
import random
import math
import sys

# ==================== 初始化 ====================
pygame.init()
WIDTH, HEIGHT = 600, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
font_path = r"simhei.ttf"
font_large = pygame.font.Font(font_path, 48)
font_mid = pygame.font.Font(font_path, 32)
font_small = pygame.font.Font(font_path, 20)
font_score = pygame.font.Font(font_path, 24)


# ==================== 颜色定义 ====================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
CYAN = (0, 255, 255)
RED = (255, 60, 60)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 128)
PURPLE = (180, 80, 255)
DARK_BLUE = (10, 10, 40)

# ==================== 星空背景 ====================
class Star:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(0.5, 3)
        self.size = random.uniform(0.5, 2.5)
        self.brightness = random.randint(100, 255)

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        c = self.brightness
        pygame.draw.circle(surface, (c, c, c), (int(self.x), int(self.y)), self.size)

stars = [Star() for _ in range(150)]

# ==================== 粒子系统 ====================
class Particle:
    def __init__(self, x, y, color, speed_range=(1, 5), size_range=(1, 4), life_range=(20, 50)):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(*speed_range)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.size = random.uniform(*size_range)
        self.life = random.randint(*life_range)
        self.max_life = self.life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.05
        self.life -= 1
        self.size *= 0.97

    def draw(self, surface):
        alpha = max(0, self.life / self.max_life)
        r = min(255, int(self.color[0] * alpha))
        g = min(255, int(self.color[1] * alpha))
        b = min(255, int(self.color[2] * alpha))
        if self.size > 0.5:
            pygame.draw.circle(surface, (r, g, b), (int(self.x), int(self.y)), int(self.size))

    def is_alive(self):
        return self.life > 0 and self.size > 0.3

particles = []

def create_explosion(x, y, color, count=30):
    for _ in range(count):
        particles.append(Particle(x, y, color))

def create_spark(x, y, color, count=8):
    for _ in range(count):
        particles.append(Particle(x, y, color, speed_range=(2, 6), size_range=(1, 3), life_range=(10, 25)))

# ==================== 玩家飞船 ====================
class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 80
        self.width = 40
        self.height = 50
        self.speed = 6
        self.hp = 5
        self.max_hp = 5
        self.shoot_cd = 0
        self.shoot_delay = 10
        self.invincible = 0
        self.power_level = 0

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
        self.x = max(self.width // 2, min(WIDTH - self.width // 2, self.x))
        self.y = max(self.height // 2, min(HEIGHT - self.height // 2, self.y))
        if self.shoot_cd > 0:
            self.shoot_cd -= 1
        if self.invincible > 0:
            self.invincible -= 1

    def shoot(self):
        if self.shoot_cd <= 0:
            self.shoot_cd = self.shoot_delay
            bullets = []
            if self.power_level == 0:
                bullets.append(Bullet(self.x, self.y - self.height // 2))
            elif self.power_level == 1:
                bullets.append(Bullet(self.x - 10, self.y - self.height // 2))
                bullets.append(Bullet(self.x + 10, self.y - self.height // 2))
            else:
                bullets.append(Bullet(self.x - 15, self.y - self.height // 2, -1))
                bullets.append(Bullet(self.x, self.y - self.height // 2, 0))
                bullets.append(Bullet(self.x + 15, self.y - self.height // 2, 1))
            return bullets
        return []

    def draw(self, surface):
        if self.invincible > 0 and self.invincible % 6 < 3:
            return
        points = [
            (self.x, self.y - self.height // 2),
            (self.x - self.width // 2, self.y + self.height // 2),
            (self.x - self.width // 4, self.y + self.height // 4),
            (self.x + self.width // 4, self.y + self.height // 4),
            (self.x + self.width // 2, self.y + self.height // 2),
        ]
        pygame.draw.polygon(surface, CYAN, points)
        pygame.draw.polygon(surface, WHITE, points, 2)
        flame_h = random.randint(8, 18)
        flame_points = [
            (self.x - 6, self.y + self.height // 4),
            (self.x, self.y + self.height // 4 + flame_h),
            (self.x + 6, self.y + self.height // 4),
        ]
        pygame.draw.polygon(surface, ORANGE, flame_points)
        if random.random() < 0.6:
            particles.append(Particle(
                self.x + random.randint(-5, 5),
                self.y + self.height // 4,
                random.choice([ORANGE, YELLOW, RED]),
                speed_range=(0.5, 2), size_range=(1, 3), life_range=(8, 18)
            ))

    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2 + 5, self.y - self.height // 2 + 5,
                           self.width - 10, self.height - 10)

# ==================== 子弹 ====================
class Bullet:
    def __init__(self, x, y, angle=0):
        self.x = x
        self.y = y
        self.speed = 10
        self.angle = angle
        self.radius = 4

    def update(self):
        self.y -= self.speed
        self.x += self.angle * 2

    def draw(self, surface):
        pygame.draw.circle(surface, GREEN, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius - 1)
        particles.append(Particle(self.x, self.y + 4, GREEN,
                                  speed_range=(0, 0.5), size_range=(1, 2), life_range=(5, 10)))

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                           self.radius * 2, self.radius * 2)

# ==================== 敌机 ====================
class Enemy:
    def __init__(self, level=1):
        self.type = random.choices(['normal', 'fast', 'tank'], weights=[60, 25, 15])[0]
        if self.type == 'normal':
            self.hp = 1
            self.speed = random.uniform(1.5, 3) + level * 0.1
            self.size = 20
            self.color = RED
            self.score = 10
        elif self.type == 'fast':
            self.hp = 1
            self.speed = random.uniform(3, 5) + level * 0.15
            self.size = 15
            self.color = YELLOW
            self.score = 20
        else:
            self.hp = 3
            self.speed = random.uniform(1, 2) + level * 0.05
            self.size = 28
            self.color = PURPLE
            self.score = 50
        self.x = random.randint(self.size, WIDTH - self.size)
        self.y = -self.size
        self.wobble = random.uniform(0.5, 2)
        self.wobble_speed = random.uniform(0.02, 0.05)
        self.time = random.uniform(0, 100)

    def update(self):
        self.time += 1
        self.y += self.speed
        self.x += math.sin(self.time * self.wobble_speed) * self.wobble

    def draw(self, surface):
        if self.type == 'normal':
            points = [
                (self.x, self.y - self.size),
                (self.x + self.size, self.y),
                (self.x, self.y + self.size),
                (self.x - self.size, self.y),
            ]
            pygame.draw.polygon(surface, self.color, points)
            pygame.draw.polygon(surface, WHITE, points, 1)
        elif self.type == 'fast':
            points = [
                (self.x, self.y + self.size),
                (self.x - self.size, self.y - self.size),
                (self.x + self.size, self.y - self.size),
            ]
            pygame.draw.polygon(surface, self.color, points)
            pygame.draw.polygon(surface, WHITE, points, 1)
        else:
            points = []
            for i in range(6):
                angle = math.pi / 3 * i - math.pi / 6
                px = self.x + self.size * math.cos(angle)
                py = self.y + self.size * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(surface, self.color, points)
            pygame.draw.polygon(surface, WHITE, points, 2)
            if self.hp < 3:
                bar_w = self.size * 2
                bar_h = 4
                bx = self.x - bar_w // 2
                by = self.y - self.size - 8
                pygame.draw.rect(surface, (60, 60, 60), (bx, by, bar_w, bar_h))
                pygame.draw.rect(surface, GREEN, (bx, by, int(bar_w * self.hp / 3), bar_h))

    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                           self.size * 2, self.size * 2)

# ==================== 道具 ====================
class PowerUp:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 2
        self.size = 12
        self.type = random.choice(['heal', 'power', 'shield'])
        self.time = 0

    def update(self):
        self.y += self.speed
        self.time += 0.1

    def draw(self, surface):
        glow = abs(math.sin(self.time * 3)) * 5
        r = self.size + glow
        if self.type == 'heal':
            color = GREEN
            pygame.draw.rect(surface, color, (int(self.x - 3), int(self.y - r), 6, int(r * 2)))
            pygame.draw.rect(surface, color, (int(self.x - r), int(self.y - 3), int(r * 2), 6))
        elif self.type == 'power':
            color = ORANGE
            points = [
                (self.x - 2, self.y - r),
                (self.x + 5, self.y - 2),
                (self.x, self.y),
                (self.x + 7, self.y + r),
                (self.x, self.y + 2),
                (self.x - 5, self.y),
            ]
            pygame.draw.polygon(surface, color, points)
        else:
            color = CYAN
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(r), 3)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(r + 3), 1)

    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                           self.size * 2, self.size * 2)

# ==================== 主游戏类 ====================
class Game:
    def __init__(self):
        self.clock = pygame.time.Clock()
        self.state = 'menu'
        self.high_score = 0
        self.frame = 0
        self.reset()

    def reset(self):
        self.player = Player()
        self.bullets = []
        self.enemies = []
        self.powerups = []
        self.score = 0
        self.level = 1
        self.frame = 0
        self.spawn_timer = 0
        self.level_timer = 0
        self.combo = 0
        self.combo_timer = 0
        self.screen_shake = 0

    def spawn_enemy(self):
        self.enemies.append(Enemy(self.level))

    async def run(self):
        running = True
        while running:
            self.clock.tick(60)
            await asyncio.sleep(0)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if self.state == 'menu' and event.key == pygame.K_SPACE:
                        self.state = 'playing'
                        self.reset()
                    elif self.state == 'gameover' and event.key == pygame.K_SPACE:
                        self.state = 'menu'

            if self.state == 'menu':
                self.draw_menu()
            elif self.state == 'playing':
                self.update_game()
                self.draw_game()
            elif self.state == 'gameover':
                self.draw_gameover()

            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def update_game(self):
        self.frame += 1
        keys = pygame.key.get_pressed()

        self.player.update(keys)
        if keys[pygame.K_SPACE]:
            new_bullets = self.player.shoot()
            self.bullets.extend(new_bullets)

        for b in self.bullets:
            b.update()
        self.bullets = [b for b in self.bullets if b.y > -10 and 0 < b.x < WIDTH]

        self.spawn_timer += 1
        spawn_rate = max(20, 60 - self.level * 3)
        if self.spawn_timer >= spawn_rate:
            self.spawn_timer = 0
            self.spawn_enemy()

        for e in self.enemies:
            e.update()

        for p in self.powerups:
            p.update()
        self.powerups = [p for p in self.powerups if p.y < HEIGHT + 20]

        for b in self.bullets[:]:
            for e in self.enemies[:]:
                if b.get_rect().colliderect(e.get_rect()):
                    e.hp -= 1
                    if b in self.bullets:
                        self.bullets.remove(b)
                    create_spark(b.x, b.y, e.color, 5)
                    if e.hp <= 0:
                        create_explosion(e.x, e.y, e.color, 25)
                        self.screen_shake = 5
                        self.score += e.score
                        self.combo += 1
                        self.combo_timer = 120
                        if self.combo > 1:
                            self.score += self.combo * 2
                        if random.random() < 0.12:
                            self.powerups.append(PowerUp(e.x, e.y))
                        self.enemies.remove(e)
                    break

        if self.player.invincible <= 0:
            for e in self.enemies[:]:
                if self.player.get_rect().colliderect(e.get_rect()):
                    self.player.hp -= 1
                    self.player.invincible = 90
                    self.screen_shake = 10
                    create_explosion(self.player.x, self.player.y, CYAN, 20)
                    self.enemies.remove(e)
                    self.combo = 0
                    if self.player.hp <= 0:
                        create_explosion(self.player.x, self.player.y, CYAN, 60)
                        create_explosion(self.player.x, self.player.y, ORANGE, 40)
                        self.high_score = max(self.high_score, self.score)
                        self.state = 'gameover'
                        return

        for p in self.powerups[:]:
            if self.player.get_rect().colliderect(p.get_rect()):
                if p.type == 'heal':
                    self.player.hp = min(self.player.max_hp, self.player.hp + 1)
                    create_spark(p.x, p.y, GREEN, 15)
                elif p.type == 'power':
                    self.player.power_level = min(2, self.player.power_level + 1)
                    create_spark(p.x, p.y, ORANGE, 15)
                else:
                    self.player.invincible = 180
                    create_spark(p.x, p.y, CYAN, 15)
                self.powerups.remove(p)

        self.enemies = [e for e in self.enemies if e.y < HEIGHT + 50]

        if self.combo_timer > 0:
            self.combo_timer -= 1
        else:
            self.combo = 0

        self.level_timer += 1
        if self.level_timer >= 600:
            self.level_timer = 0
            self.level += 1

        for p in particles[:]:
            p.update()
            if not p.is_alive():
                particles.remove(p)

        if self.screen_shake > 0:
            self.screen_shake -= 1

    def draw_menu(self):
        screen.fill(DARK_BLUE)
        for s in stars:
            s.update()
            s.draw(screen)

        title = font_large.render("星 际 守 卫", True, CYAN)
        subtitle = font_mid.render("SPACE GUARDIAN", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
        screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 270))

        if self.frame % 60 < 40:
            hint = font_mid.render("按 SPACE 开始游戏", True, YELLOW)
            screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 420))

        controls = ["方向键 / WASD  移动", "SPACE  射击"]
        for i, text in enumerate(controls):
            t = font_small.render(text, True, (180, 180, 180))
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 530 + i * 30))

        if self.high_score > 0:
            hs = font_small.render(f"最高分: {self.high_score}", True, ORANGE)
            screen.blit(hs, (WIDTH // 2 - hs.get_width() // 2, 640))

        self.frame += 1

    def draw_game(self):
        offset_x = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake else 0
        offset_y = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake else 0

        screen.fill(DARK_BLUE)
        for s in stars:
            s.update()
            s.draw(screen)

        for p in particles:
            p.draw(screen)
        for b in self.bullets:
            b.draw(screen)
        for e in self.enemies:
            e.draw(screen)
        for p in self.powerups:
            p.draw(screen)
        self.player.draw(screen)

        score_text = font_score.render(f"分数: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        level_text = font_score.render(f"等级: {self.level}", True, CYAN)
        screen.blit(level_text, (WIDTH - level_text.get_width() - 10, 10))

        if self.combo > 1:
            combo_text = font_mid.render(f"连击 x{self.combo}!", True, YELLOW)
            screen.blit(combo_text, (WIDTH // 2 - combo_text.get_width() // 2, 50))

        hp_bar_w = 150
        hp_bar_h = 12
        hp_x, hp_y = 10, 40
        pygame.draw.rect(screen, (60, 60, 60), (hp_x, hp_y, hp_bar_w, hp_bar_h))
        hp_fill = int(hp_bar_w * self.player.hp / self.player.max_hp)
        hp_color = GREEN if self.player.hp > 2 else ORANGE if self.player.hp > 1 else RED
        pygame.draw.rect(screen, hp_color, (hp_x, hp_y, hp_fill, hp_bar_h))
        pygame.draw.rect(screen, WHITE, (hp_x, hp_y, hp_bar_w, hp_bar_h), 1)
        hp_label = font_small.render("HP", True, WHITE)
        screen.blit(hp_label, (hp_x + hp_bar_w + 5, hp_y - 2))

        power_text = font_small.render(f"火力: {'★' * (self.player.power_level + 1)}", True, ORANGE)
        screen.blit(power_text, (10, 58))

    def draw_gameover(self):
        self.draw_game()

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        go_text = font_large.render("游 戏 结 束", True, RED)
        screen.blit(go_text, (WIDTH // 2 - go_text.get_width() // 2, 220))

        score_text = font_mid.render(f"最终得分: {self.score}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 310))

        hs_text = font_mid.render(f"最高纪录: {self.high_score}", True, ORANGE)
        screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, 360))

        if self.score >= self.high_score and self.score > 0:
            new_record = font_mid.render("新纪录！", True, YELLOW)
            screen.blit(new_record, (WIDTH // 2 - new_record.get_width() // 2, 410))

        if self.frame % 60 < 40:
            hint = font_small.render("按 SPACE 返回主菜单", True, (200, 200, 200))
            screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 500))

        self.frame += 1

        for p in particles[:]:
            p.update()
            if not p.is_alive():
                particles.remove(p)

# ==================== 启动游戏 ====================
if __name__ == "__main__":
    game = Game()
    asyncio.run(game.run())