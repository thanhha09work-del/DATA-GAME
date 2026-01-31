import pygame
import sys
import random
import math
from pathlib import Path

# ================== AUDIO LOW LATENCY ==================
pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=256)
pygame.init()
pygame.mixer.init()

# ================= CONFIG =================
WIDTH, HEIGHT = 1025, 685
FPS = 60
WHITE, BLACK = (255, 255, 255), (0, 0, 0)

# ================= WINDOW =================
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gala Night - Trao Thưởng Pixel White")
clock = pygame.time.Clock()

# ================= LOAD ASSETS =================
def load_assets():
    try:
        base = Path(__file__).resolve().parent

        def pick(*rel_candidates: str) -> str:
            for rel in rel_candidates:
                p = base / rel
                if p.exists():
                    return str(p)
            raise FileNotFoundError(f"Missing assets. Tried: {rel_candidates}")

        # Ưu tiên dùng assets trong thư mục gala/ (có sẵn trong repo)
        bg_path = pick(
            "gala/gala.png",
            "đồ họa/sân.png",
            "bg_gate.png",
        )
        walk_back_path = pick("gala/quay.png", "đồ họa/quay.png")
        stand_front_path = pick("gala/nhan.png", "đồ họa/nhan.png")
        award_path = pick("gala/thưởng.png", "đồ họa/thưởng.png")
        portrait_path = pick("gala/bttg.png", "đồ họa/bttg.png")

        victory_path = pick(
            "gala/victory-chime-366449.mp3",
            "LEVELUP.mp3",
            "start bg.mp3",
        )
        # Không thấy file typewriter trong repo → fallback sang thoại chạy.wav
        type_path = pick(
            "thoại chạy.wav",
            "click.wav",
        )

        bg = pygame.image.load(bg_path).convert()
        bg = pygame.transform.smoothscale(bg, (WIDTH, HEIGHT))

        walk_back = pygame.image.load(walk_back_path).convert_alpha()
        walk_back = pygame.transform.smoothscale(walk_back, (120, 220))

        stand_front = pygame.image.load(stand_front_path).convert_alpha()
        stand_front = pygame.transform.smoothscale(stand_front, (120, 220))

        award = pygame.image.load(award_path).convert_alpha()
        award = pygame.transform.smoothscale(award, (120, 200))

        portrait = pygame.image.load(portrait_path).convert_alpha()
        portrait = pygame.transform.smoothscale(portrait, (160, 200))

        victory_snd = pygame.mixer.Sound(victory_path)
        victory_snd.set_volume(0.6)

        type_snd = pygame.mixer.Sound(type_path)
        type_snd.set_volume(0.25)
    except:
        bg = pygame.Surface((WIDTH, HEIGHT)); bg.fill((30, 30, 30))
        walk_back = stand_front = award = portrait = pygame.Surface((100, 200))
        victory_snd = type_snd = None

    return bg, walk_back, stand_front, award, portrait, victory_snd, type_snd

BG_IMG, WALK_BACK, STAND_FRONT, AWARD_IMG, PORTRAIT, victory_sound, type_snd = load_assets()

# ================= FONT =================
font = pygame.font.SysFont("Segoe UI", 22, bold=True)
font_title = pygame.font.SysFont("Segoe UI", 26, bold=True)

# ================= STATE & LOGIC =================
player_x, player_y = WIDTH // 2 - 60, HEIGHT - 180
speed = 4
facing = "front"
state = "PLAY"
zoom = 1.0
TARGET_ZOOM = 1.5
ZOOM_SPEED = 0.01
music_played = False

camera_surface = pygame.Surface((WIDTH, HEIGHT))
TALK_ZONE = pygame.Rect(350, 102, 400, 160)
AWARD_POS = (WIDTH // 2, 480)

dialogues = [
    ("Chỉ huy", "Chúc mừng em đã hoàn thành xuất sắc nhiệm vụ được giao."),
    ("Chỉ huy", "Tinh thần trách nhiệm và nỗ lực của em đã góp phần tạo nên thành công chung."),
    ("Chỉ huy", "Đây là phần thưởng xứng đáng dành cho em."),
]

dialogue_index = 0
char_index = 0.0
typing_speed = 0.4
last_char_count = 0

# ================= 🔊 TYPE SOUND CONFIG (SỬA Ở ĐÂY) =================
CHAR_SKIP = 3          # 3 ký tự kêu 1 lần (nghe nhanh – gọn)
TYPE_CUT_MS = 120      # cắt ngắn sound (ms)
char_sound_count = 0
# ======================================================

# ================= PHÁO HOA =================
class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        angle = random.uniform(0, 2 * math.pi)
        p_speed = random.uniform(2, 6)
        self.vx, self.vy = math.cos(angle) * p_speed, math.sin(angle) * p_speed
        self.life = random.randint(40, 70)
        self.color, self.size = color, random.randint(2, 4)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1

class Firework:
    def __init__(self):
        self.x, self.y = random.randint(200, WIDTH - 200), random.randint(120, 300)
        color = random.choice([(255,80,80), (255,215,0), (80,200,255), (150,255,150)])
        self.particles = [Particle(self.x, self.y, color) for _ in range(60)]

    def update(self):
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

fireworks = []
last_firework_time = 0

# ================= HÀM HỖ TRỢ =================
def wrap_text(text, font, max_width):
    words = text.split(" ")
    lines, current = [], ""
    for w in words:
        if font.size(current + w)[0] <= max_width:
            current += w + " "
        else:
            lines.append(current)
            current = w + " "
    lines.append(current)
    return lines

def draw_pixel_dialogue(surface, speaker, visible_text):
    bx, by, bw, bh = 60, HEIGHT - 200, WIDTH - 120, 160
    pygame.draw.rect(surface, (40, 40, 40), (bx + 6, by + 6, bw, bh))
    pygame.draw.rect(surface, WHITE, (bx, by, bw, bh))
    pygame.draw.rect(surface, BLACK, (bx, by, bw, bh), 3)

    name_txt = font_title.render(speaker, True, (34, 139, 34))
    surface.blit(name_txt, (bx + 25, by + 15))

    wrapped = wrap_text(visible_text, font, bw - 220)
    for i, line in enumerate(wrapped):
        txt = font.render(line, True, (40, 40, 40))
        surface.blit(txt, (bx + 25, by + 60 + i * 28))

    surface.blit(PORTRAIT, PORTRAIT.get_rect(bottomright=(bx + bw - 10, by + bh - 5)))
    hint = font.render("Enter >", True, (180, 180, 180))
    surface.blit(hint, (bx + bw - 180, by + bh - 30))

# ================= MAIN LOOP =================
running = True
while running:
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            if state == "DIALOGUE":
                full_text = dialogues[dialogue_index][1]
                if int(char_index) < len(full_text):
                    char_index = float(len(full_text))
                else:
                    dialogue_index += 1
                    char_index = 0.0
                    last_char_count = 0
                    char_sound_count = 0   # 🔧 reset sound counter
                    if dialogue_index >= len(dialogues):
                        state = "AWARD"

    if state == "PLAY":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            player_y -= speed; facing = "back"
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            player_y += speed; facing = "front"
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            player_x -= speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            player_x += speed

        if pygame.Rect(player_x, player_y, 120, 220).colliderect(TALK_ZONE):
            state, facing = "DIALOGUE", "front"

    elif state == "DIALOGUE":
        full_text = dialogues[dialogue_index][1]

        if char_index < len(full_text):
            char_index += typing_speed

            if int(char_index) > last_char_count:
                if type_snd:
                    type_snd.play (maxtime = 400)
                    last_char_count = int(char_index)


    elif state == "AWARD":
        if not music_played and victory_sound:
            victory_sound.play()
            music_played = True

        if zoom < TARGET_ZOOM:
            zoom += ZOOM_SPEED

        if current_time - last_firework_time > 500:
            fireworks.append(Firework())
            last_firework_time = current_time

        for fw in fireworks:
            fw.update()

        fireworks = [fw for fw in fireworks if fw.particles]

    camera_surface.blit(BG_IMG, (0, 0))

    if state == "AWARD":
        award_rect = AWARD_IMG.get_rect(midbottom=AWARD_POS)
        camera_surface.blit(AWARD_IMG, award_rect)
        for fw in fireworks:
            for p in fw.particles:
                pygame.draw.circle(camera_surface, p.color, (int(p.x), int(p.y)), p.size)
    else:
        img = WALK_BACK if facing == "back" else STAND_FRONT
        camera_surface.blit(img, (player_x, player_y))

    if state == "DIALOGUE":
        speaker, text = dialogues[dialogue_index]
        draw_pixel_dialogue(camera_surface, speaker, text[:int(char_index)])

    if zoom > 1.0:
        scaled = pygame.transform.smoothscale(
            camera_surface, (int(WIDTH * zoom), int(HEIGHT * zoom))
        )
        offset_x = WIDTH // 2 - int(AWARD_POS[0] * zoom)
        offset_y = HEIGHT // 2 - int(AWARD_POS[1] * zoom) + 250
        screen.fill(BLACK)
        screen.blit(scaled, (offset_x, offset_y))
    else:
        screen.blit(camera_surface, (0, 0))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
