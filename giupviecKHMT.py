import pygame
import math

# ================== CONFIG ==================
WIDTH, HEIGHT = 1200, 800
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Data Journey – Correct Position")
clock = pygame.time.Clock()

# ================== LOAD BACKGROUND ==================
background = pygame.image.load("1.png").convert_alpha()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

# ================== ICON DEFINITIONS ==================
# ⚠️ Các số x, y, w, h PHẢI đo từ ảnh gốc DATA JOURRNEY Military Term.png
ICON_DATA = [
    {
        "path": "hat.png",
        "x": 100,
        "y": 265,
        "w": 350,
        "h": 240,
        "amp": 8,
        "speed": 2.0,
        "phase": 0
    },
    {
        "path": "weird icon.png",
        "x": 850,
        "y": 330,
        "w": 140,
        "h": 140,
        "amp": 8,
        "speed": 2.0,
        "phase": 1
    },
    {
        "path": "star.png",
        "x": 280,
        "y": 130,
        "w": 260,
        "h": 230,
        "amp": 10,
        "speed": 2.0,
        "phase": 2
    },
    {
        "path": "tank.png",
        "x": 720,
        "y": 163,
        "w": 180,
        "h": 150,
        "amp": 10,
        "speed": 2.0,
        "phase": 3
    }
]

# ================== LOAD ICONS ==================
icons = []

for icon in ICON_DATA:
    img = pygame.image.load(icon["path"]).convert_alpha()
    img = pygame.transform.scale(img, (icon["w"], icon["h"]))

    icons.append({
        "img": img,
        "x": icon["x"],
        "y": icon["y"],
        "amp": icon["amp"],
        "speed": icon["speed"],
        "phase": icon["phase"]
    })

# ================== MAIN LOOP ==================
time = 0.0
running = True

while running:
    clock.tick(FPS)
    time += 0.05

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Draw background
    screen.blit(background, (0, 0))

    # Draw icons with floating animation
    for icon in icons:
        offset_y = math.sin(time * icon["speed"] + icon["phase"]) * icon["amp"]
        screen.blit(icon["img"], (icon["x"], icon["y"] + offset_y))

    pygame.display.flip()

pygame.quit()
