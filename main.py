import pygame
import sys
import os
import time

# =========================
# INITIALISATION
# =========================
pygame.init()

WIDTH, HEIGHT = 900, 450
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simulation Véhicule FOTA - 2D")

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
    if city_img:
        screen.blit(city_img, (0, 0))
    else:
        screen.fill(WHITE)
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
    if car_img:
        screen.blit(car_img, (600, 200))
    else:
        # Voiture dessinée
        pygame.draw.rect(screen, GRAY, (620, 240, 220, 70))
        pygame.draw.circle(screen, BLACK, (650, 320), 15)
        pygame.draw.circle(screen, BLACK, (800, 320), 15)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
