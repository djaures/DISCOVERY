import pygame
import sys
import os
import time
import math

# =========================
# INITIALISATION
# =========================
pygame.init()

WIDTH, HEIGHT = 900, 450
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simulation Véhicule FOTA - 2D")

# =========================
# PARAMÈTRES VOITURE
# =========================
car_width, car_height = 60, 30
car_x, car_y = 100, HEIGHT // 2
car_angle = 0  # 0 = droite
car_speed = 0
car_max_speed = 5
car_acc = 0.1
car_turn_speed = 3  # degrés

# Obstacles (exemple)
obstacles = [pygame.Rect(400, 200, 60, 60), pygame.Rect(700, 100, 40, 120)]

# Limites de la route (bordures)
road_rect = pygame.Rect(50, 50, WIDTH-100, HEIGHT-100)

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 36)

# =========================
# COULEURS
# =========================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)
GREEN = (0, 180, 0)
RED = (200, 0, 0)
BLUE = (0, 100, 200)

# =========================
# CHARGEMENT VOITURE
# =========================
car_img = None
car_path = "assets/car.png"

if os.path.exists(car_path):
    car_img = pygame.image.load(car_path)
    car_img = pygame.transform.scale(car_img, (220, 110))

# =========================
# DONNÉES FOTA
# =========================
with open("firmware/current.txt") as f:
    firmware_version = f.read().strip()

with open("security/signature.txt") as f:
    signature_status = f.read().strip()

progress = 0
updating = True
status_message = "Vérification sécurité..."
last_update_time = time.time()

# =========================
# BOUCLE PRINCIPALE
# =========================
running = True
while running:
    screen.fill(WHITE)

    # Affichage du fond (ville)
    if city_img:
        screen.blit(city_img, (0, 0))
    else:
        screen.fill(WHITE)

# =========================
# CHARGEMENT DÉCOR (VILLE)
# =========================
city_img = None
city_path = "assets/city.png"
if os.path.exists(city_path):
    city_img = pygame.image.load(city_path)
    city_img = pygame.transform.scale(city_img, (WIDTH, HEIGHT))

# =========================
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # =========================
    # LOGIQUE DE CONDUITE AUTONOME
    # =========================
    # Exemple : suivre la route, éviter obstacles et murs
    # 1. Avancer si pas d'obstacle devant
    # 2. Tourner si obstacle ou bord détecté
    # 3. Respecter la vitesse max

    # Détection obstacle devant (rayon)
    ray_length = 40
    dx = math.cos(math.radians(car_angle)) * ray_length
    dy = math.sin(math.radians(car_angle)) * ray_length
    front_point = (car_x + dx, car_y + dy)
    car_rect = pygame.Rect(car_x - car_width//2, car_y - car_height//2, car_width, car_height)


    # Contrôle clavier prioritaire
    keys = pygame.key.get_pressed()
    manual = False
    next_angle = car_angle
    next_speed = car_speed
    if keys[pygame.K_LEFT]:
        next_angle = (car_angle - car_turn_speed) % 360
        manual = True
    if keys[pygame.K_RIGHT]:
        next_angle = (car_angle + car_turn_speed) % 360
        manual = True
    if keys[pygame.K_UP]:
        next_speed = min(car_speed + car_acc, car_max_speed)
        manual = True
    if keys[pygame.K_DOWN]:
        next_speed = max(car_speed - car_acc, 0)
        manual = True

    # Calcul de la future position
    future_x = car_x + math.cos(math.radians(next_angle)) * next_speed
    future_y = car_y + math.sin(math.radians(next_angle)) * next_speed
    future_rect = pygame.Rect(future_x - car_width//2, future_y - car_height//2, car_width, car_height)

    # Vérifier si la future position est dans la route et sans collision obstacle
    def is_valid_position(rect):
        if not road_rect.contains(rect):
            return False
        for obs in obstacles:
            if rect.colliderect(obs):
                return False
        return True

    if manual:
        if is_valid_position(future_rect):
            car_x = future_x
            car_y = future_y
            car_angle = next_angle
            car_speed = next_speed
        else:
            car_speed = 0
    else:
        # Mode auto si pas de contrôle manuel
        # Collision avec obstacles ?
        collision = False
        for obs in obstacles:
            if car_rect.colliderect(obs):
                collision = True
                break
        # Collision avec bord de route ?
        if not road_rect.contains(car_rect):
            collision = True
        # Si collision, tourner à gauche (plus fort)
        if collision:
            car_angle = (car_angle - 2*car_turn_speed) % 360
            car_speed = max(car_speed - 2*car_acc, 1)
        else:
            # Avancer tout droit
            car_speed = min(car_speed + car_acc, car_max_speed)
        # Respect du code de la route (exemple : limitation de vitesse)
        if car_speed > car_max_speed:
            car_speed = car_max_speed
        # Mise à jour position auto
        auto_future_x = car_x + math.cos(math.radians(car_angle)) * car_speed
        auto_future_y = car_y + math.sin(math.radians(car_angle)) * car_speed
        auto_future_rect = pygame.Rect(auto_future_x - car_width//2, auto_future_y - car_height//2, car_width, car_height)
        if is_valid_position(auto_future_rect):
            car_x = auto_future_x
            car_y = auto_future_y
        else:
            car_speed = 0

    # Si pas de contrôle manuel, mode auto
    if not manual:
        # Collision avec obstacles ?
        collision = False
        for obs in obstacles:
            if car_rect.colliderect(obs):
                collision = True
                break

        # Collision avec bord de route ?
        if not road_rect.contains(car_rect):
            collision = True

        # Si collision, tourner à gauche (plus fort)
        if collision:
            car_angle = (car_angle - 2*car_turn_speed) % 360
            car_speed = max(car_speed - 2*car_acc, 1)
        else:
            # Avancer tout droit
            car_speed = min(car_speed + car_acc, car_max_speed)

        # Respect du code de la route (exemple : limitation de vitesse)
        if car_speed > car_max_speed:
            car_speed = car_max_speed

        # Mise à jour position auto
        auto_future_x = car_x + math.cos(math.radians(car_angle)) * car_speed
        auto_future_y = car_y + math.sin(math.radians(car_angle)) * car_speed
        auto_future_rect = pygame.Rect(auto_future_x - car_width//2, auto_future_y - car_height//2, car_width, car_height)
        if road_rect.contains(auto_future_rect):
            car_x = auto_future_x
            car_y = auto_future_y
        else:
            car_speed = 0

    # =========================
    # LOGIQUE FOTA
    # =========================
    if updating:
        if signature_status != "VALID":
            status_message = "❌ Signature invalide"
            updating = False
        else:
            status_message = "🔐 Sécurité OK - Mise à jour FOTA"
            if progress < 100:
                if time.time() - last_update_time > 0.05:
                    progress += 1
                    last_update_time = time.time()
            else:
    # Affichage du fond (ville)
                firmware_version = "v1.1"
                status_message = "✅ Mise à jour terminée"

    # =========================
    # AFFICHAGE TEXTE
    # =========================
    title = big_font.render("🚗 Simulation Véhicule Connecté (FOTA)", True, BLACK)
    screen.blit(title, (20, 20))

    fw_text = font.render(f"Firmware actuel : {firmware_version}", True, BLUE)
    screen.blit(fw_text, (20, 80))

    status_text = font.render(status_message, True, GREEN if "OK" in status_message or "terminée" in status_message else RED)
    screen.blit(status_text, (20, 120))

    # =========================
    # BARRE DE PROGRESSION
    # =========================
    pygame.draw.rect(screen, GRAY, (20, 160, 350, 30))
    pygame.draw.rect(screen, GREEN, (20, 160, 3.5 * progress, 30))
    progress_text = font.render(f"{progress}%", True, BLACK)
    screen.blit(progress_text, (380, 160))

    # =========================
    # AFFICHAGE VOITURE
    # =========================
    # Affichage obstacles
    for obs in obstacles:
        pygame.draw.rect(screen, RED, obs)

    # Affichage route
    pygame.draw.rect(screen, (100, 100, 100), road_rect, 3)

    # Affichage voiture
    car_center = (int(car_x), int(car_y))
    car_surf = pygame.Surface((car_width, car_height), pygame.SRCALPHA)
    car_surf.fill((0,0,0,0))
    pygame.draw.rect(car_surf, BLUE, (0, 0, car_width, car_height), border_radius=8)
    rotated = pygame.transform.rotate(car_surf, -car_angle)
    rect = rotated.get_rect(center=car_center)
    screen.blit(rotated, rect.topleft)

    # Affichage du rayon de détection
    pygame.draw.line(screen, (0,255,0), car_center, front_point, 2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
