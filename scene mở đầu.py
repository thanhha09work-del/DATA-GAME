import pygame
import sys
import subprocess
import math
import os
from pathlib import Path

# =========================
# PATHS (portable, no hardcoded user paths)
# =========================
BASE_PATH = str(Path(__file__).resolve().parent)

# =========================
# DEV SHORTCUTS (test nhanh)
# Bật bằng: DEV_MODE=1 python3 "scene mở đầu.py"
# hoặc:     python3 "scene mở đầu.py" --dev
# =========================
DEV_MODE = ("--dev" in sys.argv) or (os.environ.get("DEV_MODE") == "1")
# =========================
# CẤU HÌNH CHUNG
# =========================
WIDTH, HEIGHT = 1200, 800
FPS = 60

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Data Soldier Journey")
clock = pygame.time.Clock()

# =========================
# FONTS
# =========================
FONT = pygame.font.SysFont("segoe ui", 15)
BIG_FONT = pygame.font.SysFont("segoe ui", 20)
FONT_INPUT = pygame.font.SysFont("segoe ui", 35, bold=True)
FONT_BUTTON = pygame.font.SysFont("segoe ui", 35, bold=True)

# ✅ FONT CHO SCENE THĂNG CẤP
FONT_LEVELUP_BIG = pygame.font.SysFont("segoe ui", 40, bold=True)
FONT_LEVELUP_GUIDE = pygame.font.SysFont("segoe ui", 26)
FONT_PLAYER_NAME = pygame.font.SysFont("segoe ui", 40, bold=True)

# =========================
# MÀU SẮC
# =========================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
DARK_BLUE = (20, 30, 50) 

# =========================
# BIẾN TOÀN CỤC
# =========================
player_name = ""
input_active = True

typing_speed = 0.5
dialog_index = 0
common_dialog_index = 0
common_phase = "main"
common_dialogues = []
common_option_dialogues = []
selected_task = None
typing_text = ""
typing_pos = 0
typing_done = True
mission_tasks = []
btn_do = None
btn_skill = None
skill_btn = None 
game_result = None
waiting_visual = False
def clamp(v, a, b):
    return max(a, min(b, v))
# =========================
# SOUND SYSTEM
# =========================
try:
    RESULT_FILE = f"{BASE_PATH}/visual_result.py"
    # File gala thật trong repo là "GALA-FINAL.py"
    ENDING_FILE = f"{BASE_PATH}/GALA-FINAL.py"
    sfx_type = pygame.mixer.Sound(f"{BASE_PATH}/thoại chạy.wav")
    sfx_type.set_volume(0.25)
    typing_channel = pygame.mixer.Channel(1)
    typing_channel.set_volume(0.25)

    sfx_click = pygame.mixer.Sound(f"{BASE_PATH}/click.wav")
    sfx_click.set_volume(0.6)
    click_channel = pygame.mixer.Channel(2)
    click_channel.set_volume(0.6)

    sfx_chatter = pygame.mixer.Sound(f"{BASE_PATH}/chatter.wav")
    sfx_chatter.set_volume(0.35)
    chatter_channel = pygame.mixer.Channel(3)
    TITLE_MUSIC_PATH = f"{BASE_PATH}/start bg.mp3"
    GAMEPLAY_MUSIC_PATH = f"{BASE_PATH}/nền sau start.mp3"
    LEVELUP_MUSIC_PATH = f"{BASE_PATH}/LEVELUP.mp3"
    current_music = None
    # Tạm thời dùng click nếu chưa có file levelup
    sfx_levelup = sfx_click

except Exception as e:
    print(f"Lỗi load âm thanh: {e}")
    # Tạo âm thanh giả để không crash game
    dummy_sound = pygame.mixer.Sound(buffer=bytearray([0]*100))
    sfx_type = sfx_click = sfx_chatter = sfx_levelup = dummy_sound
    typing_channel = click_channel = chatter_channel = pygame.mixer.Channel(0)

# =========================
# LOAD ẢNH
# =========================
try:
    # Ảnh môi trường cũ
    dorm_bg = pygame.image.load(f"{BASE_PATH}/ktx.PNG").convert()
    dorm_bg = pygame.transform.smoothscale(dorm_bg, (WIDTH, HEIGHT))

    bg_img = pygame.image.load(f"{BASE_PATH}/bg_gate.png").convert()
    bg_img = pygame.transform.smoothscale(bg_img, (WIDTH, HEIGHT))

    room2_bg = pygame.image.load(f"{BASE_PATH}/phong2.png").convert()
    room2_bg = pygame.transform.smoothscale(room2_bg, (WIDTH, HEIGHT))

    common_bg_back = pygame.image.load(f"{BASE_PATH}/hậu cảnh.JPG").convert()
    common_bg_back = pygame.transform.smoothscale(common_bg_back, (WIDTH, HEIGHT))

    FRONT_SCALE = 1.25
    common_bg_front = pygame.image.load(f"{BASE_PATH}/tiền canh.png").convert_alpha()
    common_bg_front = pygame.transform.smoothscale(common_bg_front, (int(WIDTH * FRONT_SCALE), int(HEIGHT * FRONT_SCALE)))

    # Ảnh nhân vật cũ
    player_walk_img = pygame.image.load(f"{BASE_PATH}/ueh gơ di chuyển.png").convert_alpha()
    player_walk_img = pygame.transform.smoothscale(player_walk_img, (int(player_walk_img.get_width() * 0.25), int(player_walk_img.get_height() * 0.25)))

    title_img_raw = pygame.image.load(f"{BASE_PATH}/1.png").convert_alpha()
    friends_img = pygame.image.load(f"{BASE_PATH}/ban cung phong.png").convert_alpha()
    friends_img = pygame.transform.smoothscale(friends_img, (int(friends_img.get_width() * 0.7), int(friends_img.get_height() * 0.7)))

    player_img = pygame.image.load(f"{BASE_PATH}/ueh girl.png").convert_alpha()
    npc_img = pygame.image.load(f"{BASE_PATH}/qk7 boi.png").convert_alpha()
    binhtram_img = pygame.image.load(f"{BASE_PATH}/binhtram.png").convert_alpha()

    mission_player_raw = pygame.image.load(f"{BASE_PATH}/chihuy.png").convert_alpha()

    # ✅ LOAD ẢNH MỚI CHO SCENE THĂNG CẤP
    try:
        uniform_player_raw = pygame.image.load(f"{BASE_PATH}/girl.png").convert_alpha()
    except:
        uniform_player_raw = player_img # Fallback nếu chưa có ảnh
    
    levelup_bg = pygame.image.load(f"{BASE_PATH}/levelup.png").convert()
    levelup_bg = pygame.transform.smoothscale(levelup_bg, (WIDTH, HEIGHT))
    # ================= ICON FLOATING (TITLE SCENE) =================
    ICON_DATA = [
        {"path": f"{BASE_PATH}/hat.png",        "x": 100, "y": 265, "w": 350, "h": 240, "amp": 8,  "speed": 2.0, "phase": 0},
        {"path": f"{BASE_PATH}/weird icon.png", "x": 850, "y": 330, "w": 140, "h": 140, "amp": 8,  "speed": 2.0, "phase": 1},
        {"path": f"{BASE_PATH}/star.png",       "x": 280, "y": 130, "w": 260, "h": 230, "amp": 10, "speed": 2.0, "phase": 2},
        {"path": f"{BASE_PATH}/tank.png",       "x": 720, "y": 163, "w": 180, "h": 150, "amp": 10, "speed": 2.0, "phase": 3},
    ]

    title_icons = []
    for icon in ICON_DATA:
        img = pygame.image.load(icon["path"]).convert_alpha()
        img = pygame.transform.smoothscale(img, (icon["w"], icon["h"]))
        title_icons.append({
            "img": img,
            "x": icon["x"],
            "y": icon["y"],
            "amp": icon["amp"],
            "speed": icon["speed"],
            "phase": icon["phase"]
        })

    title_time = 0.0
except Exception as e:
    print(f"Lỗi load ảnh: {e}")
    # Nếu lỗi load ảnh thì thoát luôn để debug đường dẫn
    pygame.quit()
    sys.exit()

# =========================
# SCALE & FUNCTIONS
# =========================
def scale_cover(img, target_w, target_h):
    iw, ih = img.get_size()
    scale = max(target_w / iw, target_h / ih)
    new_w = int(iw * scale)
    new_h = int(ih * scale)
    return pygame.transform.smoothscale(img, (new_w, new_h))

title_img = scale_cover(title_img_raw, WIDTH, HEIGHT)

def add_exp_after_task(task_key):
    if task_key == "DIEM_DANH":
        skills["define"] = min(MAX_EXP, skills["define"] + 20)
        skills["collect"] = min(MAX_EXP, skills["collect"] + 20)

    elif task_key == "NHO_CO":
        skills["collect"] = min(MAX_EXP, skills["collect"] + 20)
        skills["clean"]   = min(MAX_EXP, skills["clean"] + 20)

    elif task_key == "QUET_LA":
        skills["define"] = min(MAX_EXP, skills["define"] + 20)
        skills["clean"]  = min(MAX_EXP, skills["clean"] + 20)
def read_visual_result():
    if not os.path.exists(RESULT_FILE):
        return None

    result_data = {}
    try:
        with open(RESULT_FILE, "r") as f:
            exec(f.read(), result_data)
        return result_data.get("RESULT")
    except:
        return None
# Scale các nhân vật cũ
PLAYER_SCALE = 0.4
player_img_small = pygame.transform.smoothscale(player_img, (int(player_img.get_width() * 0.35), int(player_img.get_height() * 0.35)))

VN_SCALE_PLAYER = 1.25
VN_SCALE_NPC = 1.09
player_img_big = pygame.transform.smoothscale(player_img, (int(player_img.get_width() * VN_SCALE_PLAYER), int(player_img.get_height() * VN_SCALE_PLAYER)))
npc_img_big = pygame.transform.smoothscale(npc_img, (int(npc_img.get_width() * VN_SCALE_NPC), int(npc_img.get_height() * VN_SCALE_NPC)))
binhtram_img_big = pygame.transform.smoothscale(binhtram_img, (int(binhtram_img.get_width() * 1.2), int(binhtram_img.get_height() * 1.2)))

ROOM2_PLAYER_SCALE = 0.9
player_img_room2 = pygame.transform.smoothscale(player_img, (int(player_img.get_width() * ROOM2_PLAYER_SCALE), int(player_img.get_height() * ROOM2_PLAYER_SCALE)))

COMMON_PLAYER_SCALE = 2
player_walk_common = pygame.transform.smoothscale(player_walk_img, (int(player_walk_img.get_width() * COMMON_PLAYER_SCALE), int(player_walk_img.get_height() * COMMON_PLAYER_SCALE)))

# ✅ SCALE ẢNH CHO SCENE THĂNG CẤP
UNIFORM_SCALE = 1
uniform_player_big = pygame.transform.smoothscale(
    uniform_player_raw,
    (int(uniform_player_raw.get_width() * UNIFORM_SCALE), int(uniform_player_raw.get_height() * UNIFORM_SCALE))
)

MISSION_SELECT_PLAYER_SCALE = 1.3  # chỉnh to/nhỏ ở đây

mission_player_raw = pygame.transform.smoothscale(
    mission_player_raw,
    (
        int(mission_player_raw.get_width() * MISSION_SELECT_PLAYER_SCALE),
        int(mission_player_raw.get_height() * MISSION_SELECT_PLAYER_SCALE)
    )
)

# =========================
# TYPING SYSTEM
# =========================
def start_typing(full_text):
    global typing_text, typing_pos, typing_done
    typing_text = full_text
    typing_pos = 0
    typing_done = False
    if not typing_channel.get_busy():
        typing_channel.play(sfx_type, loops=-1)

def update_typing():
    global typing_pos, typing_done
    if typing_done:
        typing_channel.stop()
        return
    
    typing_pos += typing_speed
    if typing_pos >= len(typing_text):
        typing_pos = len(typing_text)
        typing_done = True
        typing_channel.stop()

def typed():
    return typing_text[:int(typing_pos)]
def play_music(path, volume=0.6, loop=-1):
    global current_music
    if current_music == path:
        return
    try:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loop)
        current_music = path
        print("▶️ PLAY MUSIC:", path)
    except Exception as e:
        print("❌ MUSIC ERROR:", path, e)
# =========================
# PLAYER SETUP
# =========================
player = pygame.Rect(80, HEIGHT - 170, player_img_small.get_width(), player_img_small.get_height())
PLAYER_SPEED = 4
gate_zone = pygame.Rect(WIDTH // 2 - 90, HEIGHT // 2 + 30, 180, 120)
room2_sign_zone = pygame.Rect(800, 300, 170, 230)
friends_pos = (WIDTH // 2 - friends_img.get_width() // 2 + 100, HEIGHT // 2 - 300)
friends_rect = pygame.Rect(friends_pos[0], friends_pos[1], friends_img.get_width(), friends_img.get_height())

auto_move = True
AUTO_SPEED = 4
TARGET_X = WIDTH // 6 - 50
player.x = -80
player.y = HEIGHT + 100

# =========================
# SCENE DEFINITIONS
# =========================
TITLE_SCREEN = "title_screen"
START_SCREEN = "start_screen"
FREE_MOVE_GATE = "free_move_gate"
CUTSCENE_VN = "cutscene_vn"
DORM_ENTRY = "dorm_entry"
DORM_FREE_MOVE = "dorm_free_move"
ROOM2_DOOR = "room2_door"
COMMON_ROOM = "common_room"
COMMON_DIALOGUE = "common_dialogue"
LEVEL_UP_SCENE = "level_up_scene"
MISSION_SELECT_SCENE = "mission_select_scene"
SKILL_SCENE = "skill_scene"
CLASS_MONITOR_LEVEL_UP = "class_monitor_level_up"
CLASS_MONITOR_MISSION_SELECT = "class_monitor_mission_select"
scene = TITLE_SCREEN
MISSION_FAIL = "mission_fail"
ENDING_SCENE_NAME = "ending_scene"
# =========================
# FADE SYSTEM
# =========================
FADE_NONE = 0
FADE_OUT = 1
FADE_IN = 2
fade_state = FADE_NONE
fade_alpha = 0
fade_speed = 10
next_scene = None

# =========================
# INITIAL DIALOGUE DATA
# =========================
dialogues = [
    ("Chỉ huy", "Đứng lại! Xuất trình giấy tờ."),
    ("Player", "Dạ vâng... em mới nhập ngũ hôm nay."),
    ("Chỉ huy", "Được. Theo tôi vào trong!"),
]

# =========================
# UI DRAW FUNCTIONS
# =========================
# --- MÀU & FONT CHO SCENE LEVEL UP ---
MILITARY_GREEN = (60, 100, 60) 
TEXT_GRAY = (80, 80, 80)       

FONT_TITLE_HUGE = pygame.font.SysFont("segoe ui", 48, bold=True) 
FONT_NORMAL_BOLD = pygame.font.SysFont("segoe ui", 22, bold=True)
FONT_NORMAL = pygame.font.SysFont("segoe ui", 20)

def draw_title_screen():
    x = WIDTH // 2 - title_img.get_width() // 2
    y = HEIGHT // 2 - title_img.get_height() // 2
    screen.blit(title_img, (x, y))

    btn_w, btn_h = 300, 60
    btn_x = WIDTH // 2 - btn_w // 2
    btn_y = HEIGHT - btn_h - 40
    btn_rect = pygame.Rect(btn_x, btn_y, btn_w, btn_h)

    mouse_pos = pygame.mouse.get_pos()
    btn_color = (209, 70, 73) if btn_rect.collidepoint(mouse_pos) else (150, 0, 0)

    pygame.draw.rect(screen, btn_color, btn_rect, border_radius=30)
    pygame.draw.rect(screen, WHITE, btn_rect, 2, border_radius=30)

    label = "CHƠI LẠI" if game_result == "LOSE" else "CHƠI GAME"
    btn_text = FONT_BUTTON.render(label, True, WHITE)
    screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2, btn_rect.centery - btn_text.get_height() //2))
    return btn_rect

def draw_start_screen():
    global player_name, input_active
    screen.blit(bg_img, (0, 0))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 100))
    screen.blit(overlay, (0, 0))

    input_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 - 20, 400, 60)
    pygame.draw.rect(screen, WHITE, input_rect, border_radius=10)
    pygame.draw.rect(screen, BLACK, input_rect, 3, border_radius=10)
    
    draw_text("NHẬP TÊN CỦA BẠN:", WIDTH // 2 - 150 + 50, HEIGHT // 2 - 70, BIG_FONT, WHITE)
    name_surf = FONT_INPUT.render(player_name + ("|" if input_active else ""), True, BLACK)
    screen.blit(name_surf, (input_rect.x + 20, input_rect.y + 10))

    btn_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 80, 300, 70)
    mouse_pos = pygame.mouse.get_pos()
    btn_color = (209, 70, 73) if btn_rect.collidepoint(mouse_pos) else (150, 0, 0)
    pygame.draw.rect(screen, btn_color, btn_rect, border_radius=15)
    pygame.draw.rect(screen, WHITE, btn_rect, 3, border_radius=15)

    btn_text = FONT_BUTTON.render("BẮT ĐẦU", True, WHITE)
    screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2, btn_rect.centery - btn_text.get_height() // 2))
    return btn_rect

def draw_text(text, x, y, font=FONT, color=WHITE):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))

def draw_pixel_noti(lines, x=18, y=18):
    if not lines: return
    padding_x, padding_y, line_gap = 18, 16, 4
    font_guide_title = pygame.font.SysFont("segoe ui", 24, bold=True)
    font_guide_text = pygame.font.SysFont("segoe ui", 22, bold=True)
    title_text = "[ HƯỚNG DẪN ]"
    title_w, title_h = font_guide_title.size(title_text)
    content_w, content_h = 0, 0
    for line in lines:
        w, h = font_guide_text.size(line)
        content_w = max(content_w, w)
        content_h += h + line_gap
    content_h -= line_gap
    box_w = max(title_w, content_w) + padding_x * 3
    box_h = title_h + 18 + content_h + padding_y * 2
    rect = pygame.Rect(x, y, box_w, box_h)
    pygame.draw.rect(screen, WHITE, rect)
    pygame.draw.rect(screen, BLACK, rect, 3)
    screen.blit(font_guide_title.render(title_text, True, BLACK), (rect.x + padding_x, rect.y + padding_y))
    ty = rect.y + padding_y + title_h + 10
    for line in lines:
        screen.blit(font_guide_text.render("- " + line, True, (60, 60, 60)), (rect.x + padding_x, ty))
        ty += font_guide_text.size(line)[1] + line_gap

panel_rect = pygame.Rect(30, HEIGHT - 190, WIDTH - 60, 160)
def draw_dialog_box_new(speaker, text, portrait_img=None):
    pygame.draw.rect(screen, WHITE, panel_rect)
    pygame.draw.rect(screen, BLACK, panel_rect, 3)
    font_name = pygame.font.SysFont("segoe ui", 28, bold=True)
    font_text = pygame.font.SysFont("segoe ui", 22)
    name_surf = font_name.render(speaker, True, (30, 150, 60))
    screen.blit(name_surf, (panel_rect.x + 25, panel_rect.y + 18))
    text_surf = font_text.render(text, True, (90, 90, 90))
    screen.blit(text_surf, (panel_rect.x + 25, panel_rect.y + 70))
    if portrait_img:
        scale = 0.55
        portrait = pygame.transform.smoothscale(portrait_img, (int(portrait_img.get_width() * scale), int(portrait_img.get_height() * scale)))
        px = panel_rect.right - portrait.get_width() - 20
        py = panel_rect.bottom - portrait.get_height() + 40
        screen.blit(portrait, (px, py))

# =========================================================
# ✅ HÀM VẼ GIAO DIỆN THĂNG CẤP
# =========================================================
def draw_level_up_scene_ui():
    # ===== NỀN =====
    screen.blit(levelup_bg, (0, 0))

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 60))
    screen.blit(overlay, (0, 0))

    # =================================================
    # NHÂN VẬT (BÊN TRÁI)
    # =================================================
    char_x = WIDTH // 4 - uniform_player_big.get_width() // 2 - 85
    char_y = HEIGHT // 2 - uniform_player_big.get_height() // 2 + 10

    # Vẽ nhân vật
    screen.blit(uniform_player_big, (char_x, char_y))

    # =================================================
    # ✅ FIX: TÊN NGƯỜI CHƠI (CHÈN ĐOẠN CODE TRONG ẢNH VÀO ĐÂY)
    # =================================================
    
    # ===== PLAYER NAME TRÊN ĐẦU NHÂN VẬT =====
    display_name = player_name.strip() if player_name.strip() != "" else "PLAYER"

    # Render chữ (MÀU ĐEN)
    name_surf = FONT_PLAYER_NAME.render(display_name, True, (255, 255, 255))

    # Canh giữa theo nhân vật
    name_x = char_x + uniform_player_big.get_width() // 2 - name_surf.get_width() // 2 + 35
    name_y = 160

    # VẼ CHỮ
    screen.blit(name_surf, (name_x, name_y))

    # =================================================
    # BOX THÔNG TIN (BÊN PHẢI)
    # =================================================
    panel_w, panel_h = 600, 420
    panel_x = WIDTH // 3 + 85
    panel_y = HEIGHT // 2 - panel_h // 2

    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
    pygame.draw.rect(screen, WHITE, panel_rect, border_radius=20)
    pygame.draw.rect(screen, BLACK, panel_rect, 4, border_radius=20)

    # --- TIÊU ĐỀ ---
    lbl = FONT_NORMAL_BOLD.render("Chúc mừng bạn đã trở thành", True, BLACK)
    screen.blit(lbl, (panel_rect.centerx - lbl.get_width() // 2, panel_y + 80))

    title = FONT_TITLE_HUGE.render("TRƯỞNG PHÒNG", True, MILITARY_GREEN)
    screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_y + 120))

    # --- NỘI DUNG ---
    lines = [
        "Chúc mừng bạn đã nhận chức! Nhiệm vụ",
        "của bạn là sử dụng tư duy Data để hoàn",
        "thành các nhiệm vụ hằng ngày và quản lý",
        "phòng hiệu quả."
    ]

    text_y = panel_y + 200
    for line in lines:
        surf = FONT_NORMAL.render(line, True, TEXT_GRAY)
        screen.blit(surf, (panel_rect.centerx - surf.get_width() // 2, text_y))
        text_y += 25

    # --- FOOTER ---
    footer = pygame.Rect(panel_x + 20, panel_rect.bottom - 60, panel_w - 40, 40)
    pygame.draw.rect(screen, (240, 240, 240), footer, border_radius=10)

    guide = FONT_NORMAL_BOLD.render("Nhấn phím SPACE để nhận nhiệm vụ từ chỉ huy", True, BLACK)
    screen.blit(guide, (footer.centerx - guide.get_width() // 2, footer.centery - guide.get_height() // 2))

# =========================================================
# ✅ HÀM VẼ GIAO DIỆN CHỌN NHIỆM VỤ (ĐÃ SỬA MÀU & LOGIC)
# =========================================================
def draw_mission_select_scene():
    global selected_task
    # 1. Vẽ nền
    screen.blit(levelup_bg, (0, 0))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 40))
    screen.blit(overlay, (0, 0))

    # 2. Vẽ Nhân vật & Tên
    char_x = WIDTH // 4 - mission_player_raw.get_width() // 2 - 70
    char_y = HEIGHT // 2 - mission_player_raw.get_height() // 2 + 40
    screen.blit(mission_player_raw, (char_x, char_y))

    name_surf = FONT_PLAYER_NAME.render("Chỉ huy", True, WHITE)
    screen.blit(name_surf, (char_x + 180, char_y + 120))

    # 3. Vẽ Box Nhiệm vụ
    box_x, box_y = WIDTH // 2 - 145, HEIGHT // 2 - 160
    box_w, box_h = 620, 390
    box = pygame.Rect(box_x, box_y, box_w, box_h)
    
    pygame.draw.rect(screen, WHITE, box, border_radius=30)
    pygame.draw.rect(screen, BLACK, box, 5, border_radius=30)

    # 4. Text hướng dẫn
    desc_lines = [
        "Hãy hoàn thành xuất sắc các nhiệm vụ để tích",
        "lũy kinh nghiệm (EXP) và khẳng định bản lĩnh",
        "của một Trưởng phòng thực thụ!"
    ]
    text_y = box.y + 50
    for line in desc_lines:
        surf = FONT_NORMAL.render(line, True, BLACK)
        screen.blit(surf, (box.centerx - surf.get_width() // 2, text_y))
        text_y += 25

    # ================= BUTTON LOGIC (QUAN TRỌNG) =================
    COLOR_GREEN = (86, 124, 76)  # Xanh rêu
    COLOR_WHITE = (255, 255, 255)

    # Danh sách nhiệm vụ kèm tọa độ
    # Format: (Tên hiển thị, Mã Code, Tọa độ X, Tọa độ Y)
    task_data = [
        ("Điểm danh", "DIEM_DANH", box.x + 55,  box.y + 160),
        ("Nhổ cỏ",    "NHO_CO",    box.x + 225, box.y + 160),
        ("Quét lá",   "QUET_LA",   box.x + 405, box.y + 160),
    ]

    # ✅ Anti-stuck: nếu selected_task đang là key của scene khác thì reset
    valid_keys = {k for _, k, _, _ in task_data}
    if selected_task not in valid_keys:
        selected_task = "DIEM_DANH"

    clickable_tasks = [] # Danh sách chứa Rect để click

    for text, key, x, y in task_data:
        rect = pygame.Rect(x, y, 160, 54)
        clickable_tasks.append((rect, key)) # Lưu lại để tí nữa check click

        if selected_task == key:
            # 👉 ĐANG CHỌN: Nền Xanh, Chữ Trắng
            pygame.draw.rect(screen, COLOR_GREEN, rect, border_radius=30)
            txt_surf = FONT_NORMAL_BOLD.render(text, True, COLOR_WHITE)
        else:
            # 👉 CHƯA CHỌN: Nền Trắng, Viền Xanh, Chữ Xanh
            pygame.draw.rect(screen, COLOR_WHITE, rect, border_radius=30)
            pygame.draw.rect(screen, COLOR_GREEN, rect, 3, border_radius=30)
            txt_surf = FONT_NORMAL_BOLD.render(text, True, COLOR_GREEN)

        # Căn giữa chữ
        screen.blit(txt_surf, (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

    # 5. Vẽ nút LÀM
    btn_do_rect = pygame.Rect(box.x + 55, box.bottom - 130, 190, 60)
    pygame.draw.rect(screen, COLOR_GREEN, btn_do_rect, border_radius=35)
    
    do_txt = FONT_NORMAL_BOLD.render("Làm", True, COLOR_WHITE)
    screen.blit(do_txt, (btn_do_rect.centerx - do_txt.get_width() // 2, btn_do_rect.centery - do_txt.get_height() // 2))

    # 6. Vẽ nút KỸ NĂNG (Trang trí)
    btn_skill_rect = pygame.Rect(box.centerx - 45, box.bottom - 130, 300, 60)
    pygame.draw.rect(screen, COLOR_GREEN, btn_skill_rect, border_radius=35)
    
    skill_txt = FONT_NORMAL_BOLD.render("Xem bảng kĩ năng", True, COLOR_WHITE)
    screen.blit(skill_txt, (btn_skill_rect.centerx - skill_txt.get_width() // 2, btn_skill_rect.centery - skill_txt.get_height() // 2))

    # ✅ TRẢ VỀ CÁC TỌA ĐỘ ĐỂ VÒNG LẶP CHECK CLICK
    return clickable_tasks, btn_do_rect, btn_skill_rect
# =========================================================
# ✅ HÀM VẼ GIAO DIỆN KĨ NĂNG
# =========================================================
def draw_skill_scene():
    screen.blit(levelup_bg, (0, 0))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 40))
    screen.blit(overlay, (0, 0))

    # BOX
    box = pygame.Rect(WIDTH//2 - 300, HEIGHT//2 - 200, 600, 400)
    pygame.draw.rect(screen, WHITE, box, border_radius=30)
    pygame.draw.rect(screen, BLACK, box, 4, border_radius=30)

    title = FONT_TITLE_HUGE.render("Kĩ năng", True, BLACK)
    screen.blit(title, (box.centerx - title.get_width()//2, box.y + 30))

    # ===== BAR FUNCTION =====
    def draw_bar(label, value, y):
        txt = FONT_NORMAL.render(f"{label} ( {value}/100 )", True, BLACK)
        screen.blit(txt, (box.x + 60, y))

        bar_bg = pygame.Rect(box.x + 60, y + 30, 480, 18)
        pygame.draw.rect(screen, (220,220,220), bar_bg, border_radius=10)

        bar_fill = pygame.Rect(bar_bg.x, bar_bg.y, int(480 * value / 100), 18)
        pygame.draw.rect(screen, (86,124,76), bar_fill, border_radius=10)

    draw_bar("Define Problem", skills["define"], box.y + 100)
    draw_bar("Collect Data",  skills["collect"], box.y + 160)
    draw_bar("Clean Data",    skills["clean"], box.y + 220)

    # ===== CHECK FULL =====
    all_done = all(v >= 100 for v in skills.values())
    btn_text = "HOÀN THÀNH" if all_done else "Làm tiếp"

    btn = pygame.Rect(box.centerx - 120, box.bottom - 80, 240, 55)
    pygame.draw.rect(screen, (86,124,76), btn, border_radius=30)

    txt = FONT_NORMAL_BOLD.render(btn_text, True, WHITE)
    screen.blit(txt, (btn.centerx - txt.get_width()//2, btn.centery - txt.get_height()//2))

    return btn
# =========================================================
# ✅ HÀM VẼ GIAO DIỆN THĂNG CẤP LỚP TRƯỞNG (MỚI)
# =========================================================
def draw_class_monitor_level_up_ui():
    # 1. Vẽ nền (dùng chung nền level up)
    screen.blit(levelup_bg, (0, 0))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 60))
    screen.blit(overlay, (0, 0))

    # 2. Vẽ Nhân vật (Bên trái)
    char_x = WIDTH // 4 - uniform_player_big.get_width() // 2 - 85
    char_y = HEIGHT // 2 - uniform_player_big.get_height() // 2 + 10
    screen.blit(uniform_player_big, (char_x, char_y))

    # --- Tên Player trên đầu ---
    display_name = player_name.strip() if player_name.strip() != "" else "Ha"
    name_surf = FONT_PLAYER_NAME.render(display_name, True, (255, 255, 255))
    name_x = char_x + uniform_player_big.get_width() // 2 - name_surf.get_width() // 2 + 35
    screen.blit(name_surf, (name_x, 160))

    # 3. Vẽ Box Thông tin (Bên phải)
    panel_w, panel_h = 600, 420
    panel_x = WIDTH // 3 + 85
    panel_y = HEIGHT // 2 - panel_h // 2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    pygame.draw.rect(screen, WHITE, panel_rect, border_radius=20)
    pygame.draw.rect(screen, BLACK, panel_rect, 4, border_radius=20)

    # --- Tiêu đề ---
    lbl = FONT_NORMAL_BOLD.render("Chúc mừng bạn được thăng cấp làm", True, BLACK)
    screen.blit(lbl, (panel_rect.centerx - lbl.get_width() // 2, panel_y + 60))

    title = FONT_TITLE_HUGE.render("LỚP TRƯỞNG", True, (86, 124, 76)) # Màu xanh rêu đậm
    screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_y + 100))

    # --- Nội dung Text (Chia dòng như trong ảnh) ---
    lines = [
        f"Chúc mừng \"{display_name}\" ! Các kỹ năng",
        "đã Max, giờ hãy dùng não xử lý Data điểm",
        "danh. Nhiệm vụ của bạn là EDA tìm ra",
        "phòng có mặt đầy đủ nhất và Visualize",
        "báo cáo cho chỉ huy ngay!"
    ]

    text_y = panel_y + 180
    for line in lines:
        surf = FONT_NORMAL.render(line, True, (60, 60, 60))
        screen.blit(surf, (panel_rect.centerx - surf.get_width() // 2, text_y))
        text_y += 25  # Khoảng cách dòng

    # --- Footer hướng dẫn ---
    footer_text = "Nhấn phím SPACE để bắt đầu nhiệm vụ."
    guide = FONT_NORMAL_BOLD.render(footer_text, True, BLACK)
    screen.blit(guide, (panel_rect.centerx - guide.get_width() // 2, panel_rect.bottom - 60))

def draw_class_monitor_mission_select():
    global selected_task
    screen.blit(levelup_bg, (0, 0))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 40))
    screen.blit(overlay, (0, 0))

    # ===== NHÂN VẬT =====
    char_x = WIDTH // 4 - mission_player_raw.get_width() // 2 - 70
    char_y = HEIGHT // 2 - mission_player_raw.get_height() // 2 + 40
    screen.blit(mission_player_raw, (char_x, char_y))

    name_surf = FONT_PLAYER_NAME.render("Chỉ huy", True, WHITE)
    screen.blit(name_surf, (char_x + 180, char_y + 120))

    # ===== BOX =====
    box = pygame.Rect(WIDTH//2 - 145, HEIGHT//2 - 160, 620, 360)
    pygame.draw.rect(screen, WHITE, box, border_radius=30)
    pygame.draw.rect(screen, BLACK, box, 5, border_radius=30)

    desc = [
        "Đồng chí Lớp trưởng!",
        "Hội thao sắp tới, tôi cần một đại diện ưu tú nhất.",
        "Hãy rà soát ngay bảng Data, tìm ra phòng có thành tích",
        "vượt trội ở 3 mục sau"
    ]

    TEXT_LEFT = box.x + 60   # 👈 cố định trục trái

    ty = box.y + 50
    for line in desc:
        t = FONT_NORMAL.render(line, True, BLACK)
        screen.blit(t, (TEXT_LEFT, ty))
        ty += 25

    # ===== BUTTON DATA =====
    COLOR_GREEN = (86, 124, 76)
    COLOR_WHITE = (255, 255, 255)

    task_data = [
        ("Lắp súng", "LAP_SUNG", box.x + 55,  box.y + 180),
        ("Nội vụ",   "NOI_VU",   box.x + 225, box.y + 180),
        ("3 môn PH", "3_MON_PH", box.x + 405, box.y + 180),
    ]

    # ✅ Anti-stuck: auto chọn task đầu tiên chưa hoàn thành
    valid_keys = {k for _, k, _, _ in task_data}
    if (selected_task not in valid_keys) or class_monitor_tasks_done.get(selected_task, False):
        selected_task = next((k for _, k, _, _ in task_data if not class_monitor_tasks_done.get(k, False)), None)

    clickable = []

    for text, key, x, y in task_data:
        rect = pygame.Rect(x, y, 160, 54)
        clickable.append((rect, key))

        # ================= UI STATE =================
        if class_monitor_tasks_done.get(key, False):
            # ✅ ĐÃ HOÀN THÀNH → nền xanh, chữ trắng
            pygame.draw.rect(screen, COLOR_GREEN, rect, border_radius=30)
            txt = FONT_NORMAL_BOLD.render(text, True, COLOR_WHITE)

        elif selected_task == key:
            # 👉 ĐANG CHỌN
            pygame.draw.rect(screen, COLOR_GREEN, rect, border_radius=30)
            txt = FONT_NORMAL_BOLD.render(text, True, COLOR_WHITE)

        else:
            # 👉 CHƯA CHƠI
            pygame.draw.rect(screen, COLOR_WHITE, rect, border_radius=30)
            pygame.draw.rect(screen, COLOR_GREEN, rect, 3, border_radius=30)
            txt = FONT_NORMAL_BOLD.render(text, True, COLOR_GREEN)

        screen.blit(
            txt,
            (rect.centerx - txt.get_width() // 2,
            rect.centery - txt.get_height() // 2)
        )

    # ================= BUTTON DƯỚI =================
    all_done = all(class_monitor_tasks_done.values())

    btn_text = "BÁO CÁO" if all_done else "Xem dữ liệu"

    btn = pygame.Rect(box.centerx - 140, box.bottom - 90, 280, 60)
    pygame.draw.rect(screen, COLOR_GREEN, btn, border_radius=35)

    txt = FONT_NORMAL_BOLD.render(btn_text, True, COLOR_WHITE)
    screen.blit(
        txt,
        (btn.centerx - txt.get_width() // 2,
        btn.centery - txt.get_height() // 2)
    )

    return clickable, btn
def draw_mission_fail():
    screen.fill((20, 10, 10))
    title = FONT_TITLE_HUGE.render("MISSION FAILED", True, (220, 50, 50))
    screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 60))

    sub = FONT_NORMAL.render(
        "Bạn đã thất bại quá 3 lần.",
        True,
        (220, 220, 220)
    )
    screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2))

    guide = FONT_NORMAL.render(
        "Nhấn SPACE để quay lại",
        True,
        (180, 180, 180)
    )
    screen.blit(guide, (WIDTH//2 - guide.get_width()//2, HEIGHT//2 + 40))
# =========================
# MAIN LOOP
# =========================
def reset_game_state():
    global skills, selected_task, class_monitor_tasks_done
    skills = {
        "define": 0,
        "collect": 0,
        "clean": 0
    }
    selected_task = None
    class_monitor_tasks_done = {
        "LAP_SUNG": False,
        "NOI_VU": False,
        "3_MON_PH": False
    }
# ================= SKILL / EXP =================
MAX_EXP = 100

skills = {
    "define": 0,
    "collect": 0,
    "clean": 0
}
# ================= CLASS MONITOR TASK STATUS =================
class_monitor_tasks_done = {
    "LAP_SUNG": False,
    "NOI_VU": False,
    "3_MON_PH": False
}

# Khởi tạo biến chứa vị trí nút (để tránh lỗi chưa định nghĩa ở frame đầu tiên)
current_task_rects = []
current_btn_do = None

running = True
while running:
    clock.tick(FPS)
    keys = pygame.key.get_pressed()
    # 🔥 BƯỚC QUAN TRỌNG:
    # Toàn bộ logic game phải được THỤT VÀO (Indented) bên trong while running:

    if scene != SKILL_SCENE:
        skill_btn = None
    title_time += 0.05
    # =========================
    # EVENTS
    # =========================
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # --- XỬ LÝ CLICK CHUỘT ---
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # --- LOGIC TITLE SCREEN ---
            if scene == TITLE_SCREEN:
                if pygame.Rect(WIDTH // 2 - 180, HEIGHT - 140, 360, 80).collidepoint(mx, my):
                    click_channel.play(sfx_click)

                    # 👉 THUA thì reset, CÒN LẠI thì chơi bình thường
                    if game_result == "LOSE":
                        game_result = None
                        reset_game_state()

                    scene = START_SCREEN

            # --- LOGIC START SCREEN ---
            elif scene == START_SCREEN:
                if pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 80, 300, 70).collidepoint(mx, my) and player_name.strip() != "":
                    click_channel.play(sfx_click)
                    dialogues[1] = (player_name, "Dạ vâng... em mới nhập ngũ hôm nay.")
                    scene = FREE_MOVE_GATE

            # --- ✅ LOGIC CHỌN NHIỆM VỤ (MISSION SELECT) ---
            elif scene == MISSION_SELECT_SCENE:

                # 1. Click chọn nhiệm vụ
                for rect, key in current_task_rects:
                    if rect.collidepoint(mx, my):
                        selected_task = key
                        click_channel.play(sfx_click)

                # 2. Click nút LÀM
                if current_btn_do and current_btn_do.collidepoint(mx, my):
                    click_channel.play(sfx_click)

                    # ✅ Anti-stuck: nếu chưa chọn thì mặc định task đầu tiên
                    if selected_task not in ("DIEM_DANH", "NHO_CO", "QUET_LA"):
                        selected_task = "DIEM_DANH"

                    if selected_task == "DIEM_DANH":
                        subprocess.Popen(["python3", f"{BASE_PATH}/ĐIỂM DANH FINAL.py"])
                    elif selected_task == "NHO_CO":
                        subprocess.Popen(["python3", f"{BASE_PATH}/nhổ-cỏ-bản-final.py"])
                    elif selected_task == "QUET_LA":
                        subprocess.Popen(["python3", f"{BASE_PATH}/QUÉT_FINAL.py"])

                    # ✅ cộng EXP
                    add_exp_after_task(selected_task)

                    # 👉 quay lại mission select
                    scene = MISSION_SELECT_SCENE

                # 3. Click nút XEM BẢNG KĨ NĂNG
                if btn_skill and btn_skill.collidepoint(mx, my):
                    click_channel.play(sfx_click)
                    scene = SKILL_SCENE
            elif scene == SKILL_SCENE:
                if skill_btn is not None and skill_btn.collidepoint(mx, my):
                    click_channel.play(sfx_click)

                    if all(v >= 100 for v in skills.values()):
                        scene = CLASS_MONITOR_LEVEL_UP
                        sfx_levelup.play()
                    else:
                        scene = MISSION_SELECT_SCENE
        # --- XỬ LÝ PHÍM BẤM ---
        if event.type == pygame.KEYDOWN:
            # =========================
            # DEV HOTKEYS (chỉ bật khi DEV_MODE=1 hoặc --dev)
            # =========================
            if DEV_MODE:
                # Đảm bảo có tên để UI không bị trống
                if player_name.strip() == "":
                    player_name = "DEV"

                # F6: nhảy thẳng tới chọn nhiệm vụ
                if event.key == pygame.K_F6:
                    scene = MISSION_SELECT_SCENE

                # F7: max skills + mở bảng kỹ năng (để bấm HOÀN THÀNH)
                elif event.key == pygame.K_F7:
                    skills["define"] = MAX_EXP
                    skills["collect"] = MAX_EXP
                    skills["clean"] = MAX_EXP
                    scene = SKILL_SCENE

                # F8: nhảy thẳng tới màn "BÁO CÁO" (đánh dấu 3 task đã xong)
                elif event.key == pygame.K_F8:
                    class_monitor_tasks_done["LAP_SUNG"] = True
                    class_monitor_tasks_done["NOI_VU"] = True
                    class_monitor_tasks_done["3_MON_PH"] = True
                    scene = CLASS_MONITOR_MISSION_SELECT

                # F9: giả lập WIN của visual để test nhánh cuối (poll -> gala)
                elif event.key == pygame.K_F9:
                    try:
                        with open(RESULT_FILE, "w", encoding="utf-8") as f:
                            f.write('RESULT = "WIN"')
                    except Exception as e:
                        print("DEV: không ghi được visual_result:", e)
                    waiting_visual = True

                # F10: mở thẳng gala (bỏ qua poll)
                elif event.key == pygame.K_F10:
                    subprocess.Popen(["python3", ENDING_FILE])
                    pygame.quit()
                    sys.exit()

            # Start Screen logic
            if scene == START_SCREEN:
                if event.key == pygame.K_BACKSPACE: player_name = player_name[:-1]
                elif event.key == pygame.K_RETURN and player_name.strip() != "":
                    click_channel.play(sfx_click)
                    dialogues[1] = (player_name, "Dạ vâng... em mới nhập ngũ hôm nay.")
                    scene = FREE_MOVE_GATE
                elif len(player_name) < 15 and event.unicode.isprintable(): player_name += event.unicode

            # Logic chuyển cảnh khác
            if scene == CUTSCENE_VN and event.key == pygame.K_RETURN and fade_state == FADE_NONE:
                if not typing_done:
                    typing_pos = len(typing_text); typing_done = True; typing_channel.stop()
                else:
                    if dialog_index >= len(dialogues) - 1:
                        fade_state = FADE_OUT; fade_alpha = 0; next_scene = DORM_ENTRY
                    else:
                        dialog_index += 1; start_typing(dialogues[dialog_index][1])
            
            if scene == COMMON_DIALOGUE and event.key == pygame.K_RETURN and fade_state == FADE_NONE:
                if not typing_done:
                    typing_pos = len(typing_text); typing_done = True; typing_channel.stop()
                else:
                    if common_phase == "main":
                        if common_dialog_index < len(common_dialogues) - 1:
                            common_dialog_index += 1; start_typing(common_dialogues[common_dialog_index][1])
                        else:
                            common_phase = "option"; common_dialog_index = 0; start_typing(common_option_dialogues[0][1])
                    elif common_phase == "option":
                        if common_dialog_index < len(common_option_dialogues) - 1:
                            common_dialog_index += 1; start_typing(common_option_dialogues[common_dialog_index][1])
                        else:
                            fade_state = FADE_OUT; fade_alpha = 0; next_scene = LEVEL_UP_SCENE
                            typing_done = False; typing_pos = 0; typing_channel.stop(); chatter_channel.stop()

            if scene == ROOM2_DOOR and event.key == pygame.K_RETURN and fade_state == FADE_NONE:
                fade_state = FADE_OUT; fade_alpha = 0; next_scene = COMMON_ROOM

            if scene == COMMON_ROOM and event.key == pygame.K_e and player.colliderect(friends_rect.inflate(120, 90)):
                chatter_channel.stop()
                scene = COMMON_DIALOGUE
                common_dialog_index = 0; common_phase = "main"
                common_dialogues = [
                    (player_name, "Mọi người đang bàn chuyện gì mà xôm thế?"),
                    ("Bình Trâm", f"{player_name} hả! Tụi tui đang bàn chọn Trưởng phòng bằng cách random."),
                    ("Bình Trâm", "Luật là: Ai vào phòng tiếp theo người đó làm Trưởng phòng luôn!"),
                    ("Bình Trâm", "Tham gia không?")
                ]
                common_option_dialogues = [
                    (player_name, "Nghe hay đấy :))), tui tham gia"),
                    ("Bình Trâm", "Hay mà :)) Vậy giờ phòng mình đã có trưởng phòng rồi!"),
                    ("Cả phòng", "YAYYYY!!"),
                    (player_name, "Hả? Ai?"),
                    ("Bình Trâm", f"YOU! Người tiếp đó chính là {player_name}. Đồng ý rồi là không rút lại được đâu hẹ hẹ :))")
                ]
                start_typing(common_dialogues[0][1])

            # Chuyển từ Level Up -> Mission Select
            if scene == LEVEL_UP_SCENE and event.key == pygame.K_SPACE and fade_state == FADE_NONE:
                click_channel.play(sfx_click)
                fade_state = FADE_OUT; fade_alpha = 0; next_scene = MISSION_SELECT_SCENE
            if scene == CLASS_MONITOR_LEVEL_UP and event.key == pygame.K_SPACE:
                click_channel.play(sfx_click)
                fade_state = FADE_OUT
                fade_alpha = 0
                next_scene = CLASS_MONITOR_MISSION_SELECT
            if scene == MISSION_FAIL and event.key == pygame.K_SPACE:
                game_result = "LOSE"
                reset_game_state()
                scene = TITLE_SCREEN
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if scene == CLASS_MONITOR_MISSION_SELECT:
                mx, my = event.pos

                # 1️⃣ Chọn task (chỉ khi chưa hoàn thành)
                for rect, key in current_task_rects:
                    if rect.collidepoint(mx, my) and not class_monitor_tasks_done[key]:
                        selected_task = key
                        click_channel.play(sfx_click)

                # 2️⃣ Click nút dưới
                if current_btn_do and current_btn_do.collidepoint(mx, my):
                    click_channel.play(sfx_click)

                    # ==== CHƯA XONG → CHƠI MINI GAME ====
                    if not all(class_monitor_tasks_done.values()):
                        # ✅ Anti-stuck: nếu chưa chọn task thì auto chọn task đầu tiên chưa xong
                        if selected_task not in ("LAP_SUNG", "NOI_VU", "3_MON_PH") or class_monitor_tasks_done.get(selected_task, False):
                            for k in ("LAP_SUNG", "NOI_VU", "3_MON_PH"):
                                if not class_monitor_tasks_done.get(k, False):
                                    selected_task = k
                                    break

                        if selected_task == "LAP_SUNG":
                            subprocess.Popen(["python3", f"{BASE_PATH}/mini_lap_sung.py"])
                            class_monitor_tasks_done["LAP_SUNG"] = True

                        elif selected_task == "NOI_VU":
                            subprocess.Popen(["python3", f"{BASE_PATH}/mini_noi_vu.py"])
                            class_monitor_tasks_done["NOI_VU"] = True

                        elif selected_task == "3_MON_PH":
                            subprocess.Popen(["python3", f"{BASE_PATH}/mini_3_mon_ph.py"])
                            class_monitor_tasks_done["3_MON_PH"] = True

                        # ✅ Auto nhảy qua task tiếp theo (đỡ phải chọn lại)
                        for k in ("LAP_SUNG", "NOI_VU", "3_MON_PH"):
                            if not class_monitor_tasks_done.get(k, False):
                                selected_task = k
                                break
                        else:
                            selected_task = None

                    # ==== ĐÃ XONG → BÁO CÁO ====
                    else:
                        # xoá result cũ
                        with open(RESULT_FILE, "w") as f:
                            f.write('RESULT = None')

                        subprocess.Popen(["python3", f"{BASE_PATH}/visual.py"])
                        waiting_visual = True

    # =========================
    # CHECK VISUAL RESULT (NON-BLOCK)
    # =========================
    if waiting_visual:
        visual_result = read_visual_result()

        if visual_result == "WIN":
            waiting_visual = False
            subprocess.Popen(["python3", ENDING_FILE])
            pygame.quit()
            sys.exit()

        elif visual_result == "LOSE":
            waiting_visual = False
            game_result = "LOSE"
            reset_game_state()
            scene = TITLE_SCREEN
    # =========================
    # UPDATE FADE & TRANSITIONS
    # =========================
    if fade_state == FADE_OUT:
        fade_alpha += fade_speed
        if fade_alpha >= 255:
            fade_alpha = 255
            if next_scene == DORM_ENTRY: scene = DORM_ENTRY; player.x = -60; player.y = HEIGHT - 200
            elif next_scene == ROOM2_DOOR: scene = ROOM2_DOOR; player.x = WIDTH // 2 - 120; player.y = HEIGHT - 260; player.width, player.height = player_img_room2.get_size()
            elif next_scene == COMMON_ROOM: scene = COMMON_ROOM; player.x = -450; player.y = HEIGHT - 530; auto_move = True; player.width, player.height = player_walk_common.get_size(); chatter_channel.play(sfx_chatter, loops=-1) if not chatter_channel.get_busy() else None
            elif next_scene == LEVEL_UP_SCENE: scene = LEVEL_UP_SCENE; sfx_levelup.play()
            elif next_scene == MISSION_SELECT_SCENE: scene = MISSION_SELECT_SCENE
            elif next_scene == CLASS_MONITOR_MISSION_SELECT: scene = CLASS_MONITOR_MISSION_SELECT
            next_scene = None; fade_state = FADE_IN
    elif fade_state == FADE_IN:
        fade_alpha -= fade_speed; 
        if fade_alpha <= 0: fade_alpha = 0; fade_state = FADE_NONE

    # =========================
    # UPDATE LOGIC DI CHUYỂN
    # =========================
    if scene == FREE_MOVE_GATE and fade_state == FADE_NONE:
        dx = dy = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx = -PLAYER_SPEED
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx = PLAYER_SPEED
        if keys[pygame.K_w] or keys[pygame.K_UP]: dy = -PLAYER_SPEED
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy = PLAYER_SPEED
        player.x = clamp(player.x + dx, 0, WIDTH - player.width)
        player.y = clamp(player.y + dy, 0, HEIGHT - player.height)
        if player.colliderect(gate_zone): scene = CUTSCENE_VN; dialog_index = 0; start_typing(dialogues[0][1])
    elif scene in [CUTSCENE_VN, COMMON_DIALOGUE]: update_typing()
    elif scene == DORM_ENTRY and fade_state == FADE_NONE:
        player.x += 3; scene = DORM_FREE_MOVE if player.x >= 250 else scene
    elif scene == DORM_FREE_MOVE and fade_state == FADE_NONE:
        dx = dy = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx = -PLAYER_SPEED
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx = PLAYER_SPEED
        if keys[pygame.K_w] or keys[pygame.K_UP]: dy = -PLAYER_SPEED
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy = PLAYER_SPEED
        player.x = clamp(player.x + dx, 0, WIDTH - player.width)
        player.y = clamp(player.y + dy, 0, HEIGHT - player.height)
        if player.colliderect(room2_sign_zone): fade_state = FADE_OUT; fade_alpha = 0; next_scene = COMMON_ROOM
    elif scene == COMMON_ROOM and fade_state == FADE_NONE:
        if auto_move:
            player.x += AUTO_SPEED; auto_move = False if player.x >= TARGET_X else True
        else:
            dx = dy = 0
            if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx = -PLAYER_SPEED
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx = PLAYER_SPEED
            if keys[pygame.K_w] or keys[pygame.K_UP]: dy = -PLAYER_SPEED
            if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy = PLAYER_SPEED
            player.x = clamp(player.x + dx, 0, WIDTH - player.width)
            player.y = clamp(player.y + dy, 0, HEIGHT - player.height)

    # =========================
    # DRAW (VẼ HÌNH)
    # =========================
    screen.fill(BLACK)

    if scene == TITLE_SCREEN:
        draw_title_screen()

        # ===== ICON FLOATING =====
        for icon in title_icons:
            offset_y = math.sin(title_time * icon["speed"] + icon["phase"]) * icon["amp"]
            screen.blit(icon["img"], (icon["x"], icon["y"] + offset_y))
    elif scene == START_SCREEN: draw_start_screen()
    elif scene in [FREE_MOVE_GATE, CUTSCENE_VN]:
        screen.blit(bg_img, (0, 0)); screen.blit(player_img_small, (player.x, player.y))
        if scene == FREE_MOVE_GATE: draw_pixel_noti(["Di chuyển vào cổng để nhập ngũ.", "WASD / Mũi tên để di chuyển"])
        if scene == CUTSCENE_VN: speaker, _ = dialogues[dialog_index]; draw_dialog_box_new(speaker, typed(), npc_img_big if speaker == "Chỉ huy" else player_img_big)
    elif scene in [DORM_ENTRY, DORM_FREE_MOVE]:
        screen.blit(dorm_bg, (0, 0)); screen.blit(player_walk_img, (player.x, player.y))
        if scene == DORM_FREE_MOVE: draw_pixel_noti(["Bạn đã vào khu nội trú.", "Hãy tìm phòng số 2!"])
    elif scene == ROOM2_DOOR:
        screen.blit(room2_bg, (0, 0)); screen.blit(player_img_room2, (player.x, player.y))
    elif scene == COMMON_ROOM:
        screen.blit(common_bg_back, (0, 0)); screen.blit(friends_img, friends_pos)
        screen.blit(player_img_room2, (player.x, player.y)); screen.blit(common_bg_front, (0, -150))
        if player.colliderect(friends_rect.inflate(120, 90)):
            pygame.draw.rect(screen, WHITE, (30, HEIGHT - 70, 360, 40))
            pygame.draw.rect(screen, BLACK, (30, HEIGHT - 70, 360, 45), 3)
            draw_text("Nhấn [E] để nói chuyện", 45, HEIGHT - 58, BIG_FONT, BLACK)
    elif scene == COMMON_DIALOGUE:
        screen.blit(common_bg_back, (0, 0)); screen.blit(friends_img, friends_pos)
        screen.blit(player_img_room2, (player.x, player.y)); screen.blit(common_bg_front, (0, -150))
        speaker, _ = common_dialogues[common_dialog_index] if common_phase == "main" else common_option_dialogues[common_dialog_index]
        portrait = binhtram_img_big if speaker == "Bình Trâm" else (None if speaker == "Cả phòng" else player_img_big)
        draw_dialog_box_new(speaker, typed(), portrait)
    elif scene == LEVEL_UP_SCENE:
        draw_level_up_scene_ui()
    
    # ✅ GỌI HÀM VẼ VÀ LẤY VỊ TRÍ NÚT MỚI NHẤT
    elif scene == MISSION_SELECT_SCENE:
        current_task_rects, current_btn_do, btn_skill = draw_mission_select_scene()

    if scene == SKILL_SCENE:
        skill_btn = draw_skill_scene()
    if scene == CLASS_MONITOR_LEVEL_UP:
        draw_class_monitor_level_up_ui()
    elif scene == CLASS_MONITOR_MISSION_SELECT:
        current_task_rects, current_btn_do = draw_class_monitor_mission_select()
    elif scene == MISSION_FAIL:
        draw_mission_fail()
    if fade_alpha > 0:
        fade_surface = pygame.Surface((WIDTH, HEIGHT))
        fade_surface.fill(BLACK)
        fade_surface.set_alpha(fade_alpha)
        screen.blit(fade_surface, (0, 0))
    # =========================
    # MUSIC BY SCENE (CHUẨN)
    # =========================
    if scene in (TITLE_SCREEN, START_SCREEN):
        play_music(TITLE_MUSIC_PATH, volume=0.6)

    elif scene in (
        FREE_MOVE_GATE,
        CUTSCENE_VN,
        DORM_ENTRY,
        DORM_FREE_MOVE,
        ROOM2_DOOR,
        COMMON_ROOM,
        COMMON_DIALOGUE,
    ):
        play_music(GAMEPLAY_MUSIC_PATH, volume=0.5)

    elif scene in (LEVEL_UP_SCENE, CLASS_MONITOR_LEVEL_UP):
        play_music(LEVELUP_MUSIC_PATH, volume=0.55)

    else:
        # Các scene còn lại thì tắt nhạc nền
        if current_music is not None:
            pygame.mixer.music.stop()
            current_music = None

    # ✅ LUÔN LUÔN FLIP Ở CUỐI FRAME
    pygame.display.flip()

pygame.quit()
sys.exit()
