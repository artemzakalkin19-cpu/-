import pygame
import random
import math
import sys

# Инициализация
pygame.init()
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Зоммикс — Простая версия")

# Цвета
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)

# Игрок
player_x, player_y = WIDTH // 2, HEIGHT // 2
player_size = 15
speed = 4

# Зомби и пули
zombies = []
bullets = []
kills = 0
health = 100

# Шрифт
font = pygame.font.SysFont(None, 24)

# Таймер для ограничения стрельбы
last_shot = 0
shot_cooldown = 250  # миллисекунд между выстрелами

# Основной цикл
clock = pygame.time.Clock()
running = True

while running:
    current_time = pygame.time.get_ticks()
    screen.fill(BLACK)

    # События
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # ЛКМ — выстрел
                # Проверка кулдауна
                if current_time - last_shot > shot_cooldown:
                    mx, my = pygame.mouse.get_pos()
                    angle = math.atan2(my - player_y, mx - player_x)
            dx = math.cos(angle) * 8
            dy = math.sin(angle) * 8  # Удалён обратный слэш
            bullets.append([player_x, player_y, dx, dy])
            last_shot = current_time

    # Управление
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w]: player_y -= speed
    if keys[pygame.K_s]: player_y += speed
    if keys[pygame.K_a]: player_x -= speed
    if keys[pygame.K_d]: player_x += speed

    # Границы игрока
    player_x = max(player_size, min(WIDTH - player_size, player_x))
    player_y = max(player_size, min(HEIGHT - player_size, player_y))

    # Создание зомби
    if random.randint(1, 50) == 1:
        side = random.choice(['top', 'bottom', 'left', 'right'])
        if side == 'top':
            zombies.append([random.randint(0, WIDTH), -10])
        elif side == 'bottom':
            zombies.append([random.randint(0, WIDTH), HEIGHT + 10])
        elif side == 'left':
            zombies.append([-10, random.randint(0, HEIGHT)])
        else:
            zombies.append([WIDTH + 10, random.randint(0, HEIGHT)])

    # Движение зомби к игроку
    zombies_to_remove = []
    for z in zombies:
        angle = math.atan2(player_y - z[1], player_x - z[0])
        z[0] += math.cos(angle) * 2
        z[1] += math.sin(angle) * 2

        # Столкновение с игроком
        dist = math.sqrt((player_x - z[0])**2 + (player_y - z[1])**2)
        if dist < player_size + 10:
            health -= 1
            zombies_to_remove.append(z)

    # Удаление зомби после проверки
    for z in zombies_to_remove:
        if z in zombies:
            zombies.remove(z)

    # Движение пуль
    bullets_to_remove = []
    zombies_to_remove_from_bullets = []

    for b in bullets:
        b[0] += b[2]
        b[1] += b[3]

        # Проверка выхода за границы экрана
        if not (0 <= b[0] <= WIDTH and 0 <= b[1] <= HEIGHT):
            bullets_to_remove.append(b)
        else:
            # Проверка столкновения с зомби
            for z in zombies[:]:  # Копируем список, чтобы безопасно удалять
                dist = math.sqrt((b[0] - z[0])**2 + (b[1] - z[1])**2)
                if dist < 10:
                    kills += 1
                    bullets_to_remove.append(b)
                    if z not in zombies_to_remove_from_bullets:
                        zombies_to_remove_from_bullets.append(z)  # Добавляем только один раз
                    break  # Выходим после первого попадания

    # Удаление объектов после проверок
    for b in bullets_to_remove:
        if b in bullets:
            bullets.remove(b)
    for z in zombies_to_remove_from_bullets:
        if z in zombies:
            zombies.remove(z)

    # Проверка окончания игры
    if health <= 0:
        running = False
        print(f"Игра окончена! Вы убили {kills} зомби.")

    # Отрисовка
    pygame.draw.circle(screen, BLUE, (player_x, player_y), player_size)
    for z in zombies:
        pygame.draw.circle(screen, RED, (int(z[0]), int(z[1])), 10)
    for b in bullets:
        pygame.draw.rect(screen, GREEN, (int(b[0]), int(b[1]), 5, 5))

    # Статистика
    text = font.render(f"Убито: {kills} | Здоровье: {health}", True, WHITE)
    screen.blit(text, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
