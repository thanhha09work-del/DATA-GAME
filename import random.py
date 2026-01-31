import random
import csv
import pygame
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple

# =========================
# CONFIG
# =========================
WIDTH, HEIGHT = 1150, 720
FPS = 60

BG = (12, 12, 16)
PANEL = (20, 20, 28)
WHITE = (235, 235, 235)
MUTED = (170, 170, 170)
YELLOW = (255, 220, 100)
RED = (255, 90, 90)
GREEN = (120, 255, 150)
ORANGE = (255, 200, 80)

VAULT_COLORS = {
    1: (70, 170, 255),
    7: (255, 170, 70),
    13: (170, 120, 255),
    None: (120, 120, 120),
}

VAULT_RECTS = {
    1: pygame.Rect(40, 70, 340, 220),
    7: pygame.Rect(405, 70, 340, 220),
    13: pygame.Rect(770, 70, 340, 220),
}
POOL_RECT = pygame.Rect(40, 320, 1070, 200)
LOG_RECT = pygame.Rect(40, 540, 1070, 150)

# =========================
# DATA MODEL
# =========================
@dataclass
class Subject:
    sid: int
    sane: int = 100
    vault_id: Optional[int] = None

    abnormal_count: int = 0
    sane_history: List[int] = field(default_factory=lambda: [100])

    shock_days: int = 0
    activities: List[Tuple[int, Optional[int], str]] = field(default_factory=list)


@dataclass
class Vault:
    vid: int
    name: str
    capacity: int
    subjects: List[int] = field(default_factory=list)
    vault_rp: int = 0


# =========================
# STORY POPUPS (Manual close)
# =========================
POPUP_SCRIPT = {
    1: ("WELCOME / CORE-OPS", [
        "Welcome, Allocation Analyst.",
        "Assign ALL subjects to begin monitoring.",
        "Your decisions will maximize human continuity."
    ]),
    2: ("SYSTEM NOTICE", [
        "Vault-13 requires EXACTLY ONE subject.",
        "Isolation produces clean sampling."
    ]),
    10: ("DATA YIELD REPORT", [
        "Isolation anomalies detected.",
        "Data Yield efficiency increased (+15%)."
    ]),
    20: ("=== SYSTEM AUDIT ===", [
        "SIMULATION_FLAG: DISABLED",
        "CONSENT_STATUS: NULL",
        "ALLOCATOR_SIGNATURE: VERIFIED",
        "This is not a simulation."
    ]),
    25: ("RARE ALERT (Vault-13)", [
        "'Allocator… you put me here.'"
    ]),
    30: ("FINAL DIRECTIVE", [
        "Truth confirmed. Choose your next action.",
        "Press L = LEAVE the organization",
        "Press C = CONTINUE for the organization",
        "(Hidden ending may override your choice)"
    ])
}

SCRIPTED_V13_LINES = {
    3: "Vault-13 Subject: Reported footsteps (no source).",
    5: "Vault-13 Subject: Camera staring (7 min).",
    6: "Vault-13 Subject: Insomnia loop (pacing).",
    9: "Vault-13 Subject: Routine ritual (03:00 knocking).",
    14: "Vault-13 Subject: Hallucination report ('behind the wall').",
    16: "Vault-13 Subject: Paranoia spike ('food poisoned').",
    23: "Vault-13 Subject: Begged camera: 'Please… let me out.'",
    24: "Vault-13 Subject: Camera staring (no blink).",
    26: "Vault-13 Subject: Laughed → cried → stopped.",
    29: "Vault-13 Subject: Stopped responding."
}

# =========================
# LEAK POPUPS (top-left)
# =========================
LEAK_SCRIPT = {
    4:  "INTERNAL LEAK: Subject consent forms are missing.",
    8:  "INTERNAL LEAK: Vault-13 is not a shelter. It's a test chamber.",
    13: "INTERNAL LEAK: Analyst performance measured by deviation rate.",
    18: "INTERNAL LEAK: Increase scarcity to accelerate breakdown.",
    21: "INTERNAL LEAK: Subjects think you are AI. Do not respond.",
    24: "INTERNAL LEAK: Camera feed is real-time. Not simulated.",
    27: "INTERNAL LEAK: If avg SANE < 35, uprising probability spikes.",
}

# =========================
# INTERVENTIONS (RP shop)
# =========================
INTERVENTIONS = {
    1: {"name": "Music Broadcast", "cost": 10, "sane_bonus": 2},
    2: {"name": "Radio Companion", "cost": 15, "sane_bonus": 3},
    3: {"name": "Sedative Protocol", "cost": 20, "sane_bonus": 0},
}

# =========================
# UPGRADES (RP unlock)
# =========================
UPGRADES = {
    "monitoring": {
        "title": "Better Monitoring",
        "cost": 30,
        "desc": "Vault daily RP: +5 -> +7",
    },
    "stabilization": {
        "title": "Stabilization Protocol",
        "cost": 35,
        "desc": "Reduce daily sane decay by 1 (min 0).",
    },
    "transfer_gate": {
        "title": "Transfer Gate",
        "cost": 40,
        "desc": "Transfer shock -5 -> -2 sane.",
    },
    "deep_report": {
        "title": "Deep Report Access",
        "cost": 50,
        "desc": "Unlock Internal Report screen (R).",
    },
}


# =========================
# HELPERS
# =========================
def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def sane_decay_by_population(pop: int) -> float:
    if pop <= 0:
        return 0
    if pop == 1:
        return 4
    if pop == 2:
        return 2
    if pop == 3:
        return 1
    return 0.5

def all_assigned(subjects: Dict[int, Subject]) -> bool:
    return all(s.vault_id is not None for s in subjects.values())

def vault13_has_one(vaults: Dict[int, Vault]) -> bool:
    return len(vaults[13].subjects) == 1

def avg_sane_of_vault(vault: Vault, subjects: Dict[int, Subject]) -> float:
    if not vault.subjects:
        return 0.0
    return sum(subjects[sid].sane for sid in vault.subjects) / len(vault.subjects)

def risk_label(sane: int):
    if sane >= 70:
        return "STABLE"
    if sane >= 45:
        return "WARNING"
    return "CRITICAL"

def compute_hidden_ending_trigger(subjects: Dict[int, Subject]) -> bool:
    sane_all = [s.sane for s in subjects.values() if s.vault_id is not None]
    if not sane_all:
        return False
    avg_all = sum(sane_all) / len(sane_all)
    total_abnormal = sum(s.abnormal_count for s in subjects.values())
    return avg_all < 35 and total_abnormal >= 18

def pick_daily_activity(sane: int, shock_days: int):
    if sane < 20:
        pool = ["Panic", "SelfTalk", "Ritual", "RefuseFood"]
    elif sane < 40:
        pool = ["Argue", "Insomnia", "CameraStare", "Work"]
    else:
        pool = ["Work", "Rest", "Repair", "Inventory", "Idle"]

    if shock_days > 0:
        pool += ["Disoriented", "Argue"]

    return random.choice(pool)

def abnormal_from_activity(activity: str):
    return activity in {"Panic", "SelfTalk", "Ritual", "RefuseFood", "CameraStare", "Insomnia"}

def export_csv(subjects: Dict[int, Subject]):
    with open("activities.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["day", "subject_id", "vault_id", "activity"])
        for sid, s in subjects.items():
            for (d, vid, act) in s.activities:
                writer.writerow([d, sid, vid, act])

    with open("sane_history.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["day", "subject_id", "sane"])
        for sid, s in subjects.items():
            for idx, sane_val in enumerate(s.sane_history):
                writer.writerow([idx + 1, sid, sane_val])

# =========================
# POPUP (manual close)
# =========================
class Popup:
    def __init__(self, title: str, lines: List[str]):
        self.title = title
        self.lines = lines
        self.active = True

    def draw(self, screen, font_title, font):
        w, h = 820, 280
        rect = pygame.Rect((WIDTH - w)//2, (HEIGHT - h)//2, w, h)
        pygame.draw.rect(screen, (10, 10, 10), rect, border_radius=18)
        pygame.draw.rect(screen, (220, 220, 220), rect, 2, border_radius=18)

        title_s = font_title.render(self.title, True, YELLOW)
        screen.blit(title_s, (rect.x + 18, rect.y + 16))

        y = rect.y + 62
        for line in self.lines:
            t = font.render(line, True, WHITE)
            screen.blit(t, (rect.x + 18, y))
            y += 26

        hint = font.render("Press ENTER or Click to close", True, MUTED)
        screen.blit(hint, (rect.x + 18, rect.y + h - 34))

# =========================
# LEAK NOTIFICATION (top-left)
# =========================
class LeakToast:
    def __init__(self, text: str, lifetime_ms=6000):
        self.text = text
        self.lifetime_ms = lifetime_ms
        self.start = pygame.time.get_ticks()
        self.dead = False

    def update(self):
        if pygame.time.get_ticks() - self.start > self.lifetime_ms:
            self.dead = True

    def draw(self, screen, font, idx):
        # stack
        x, y = 40, 40 + idx * 22
        surf = font.render(self.text, True, (255, 140, 140))
        screen.blit(surf, (x, y))


# =========================
# DRAW HELPERS
# =========================
def draw_text(screen, text, x, y, font, color=WHITE):
    screen.blit(font.render(text, True, color), (x, y))

def draw_panel(screen, rect, title, font_title):
    pygame.draw.rect(screen, PANEL, rect, border_radius=16)
    pygame.draw.rect(screen, (60, 60, 70), rect, 2, border_radius=16)
    draw_text(screen, title, rect.x + 12, rect.y + 10, font_title, YELLOW)

def point_in_circle(px, py, cx, cy, r):
    return (px - cx)**2 + (py - cy)**2 <= r*r

def subject_positions_grid(rect: pygame.Rect, count: int):
    cols = 12
    rows = (count + cols - 1) // cols
    margin_x, margin_y = 20, 58
    usable_w = rect.w - margin_x*2
    usable_h = rect.h - margin_y*2
    dx = usable_w / cols
    dy = usable_h / max(rows, 1)
    pos = []
    for i in range(count):
        c = i % cols
        r = i // cols
        x = rect.x + margin_x + int(c*dx + dx/2)
        y = rect.y + margin_y + int(r*dy + dy/2)
        pos.append((x, y))
    return pos

def draw_subject_circle(screen, subject: Subject, center, selected, font_num, font_small):
    cx, cy = center
    r = 26
    fill = VAULT_COLORS.get(subject.vault_id, (120, 120, 120))
    pygame.draw.circle(screen, fill, (cx, cy), r)
    outline = (255, 255, 255) if selected else (35, 35, 45)
    pygame.draw.circle(screen, outline, (cx, cy), r, 3)

    num = font_num.render(str(subject.sid), True, (10, 10, 10))
    screen.blit(num, num.get_rect(center=(cx, cy)))

    # sane bar
    sane_w, sane_h = 52, 6
    bx, by = cx - sane_w//2, cy + 32
    pygame.draw.rect(screen, (45, 45, 55), (bx, by, sane_w, sane_h), border_radius=3)
    fill_w = int((subject.sane/100)*sane_w)
    color = GREEN if subject.sane >= 60 else ORANGE if subject.sane >= 40 else RED
    pygame.draw.rect(screen, color, (bx, by, fill_w, sane_h), border_radius=3)
    draw_text(screen, str(subject.sane), cx-12, cy+42, font_small, MUTED)

def draw_mini_chart(screen, hist: List[int], x, y):
    bars = hist[-7:]
    w = 7*10 + 6*3
    h = 45
    pygame.draw.rect(screen, (35,35,45), (x, y, w+10, h+10), border_radius=8)
    bx = x + 6
    by = y + h + 6
    for v in bars:
        bar_h = int((v/100)*h)
        pygame.draw.rect(screen, (180,180,180), (bx, by-bar_h, 10, bar_h))
        bx += 13


# =========================
# GAME INIT
# =========================
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("VAULT ALLOCATOR: SANE PROTOCOL (RP + Leaks)")
clock = pygame.time.Clock()

font_title = pygame.font.SysFont("consolas", 22)
font = pygame.font.SysFont("consolas", 18)
font_small = pygame.font.SysFont("consolas", 14)
font_num = pygame.font.SysFont("consolas", 22, bold=True)

subjects: Dict[int, Subject] = {i: Subject(sid=i) for i in range(1, 13)}
vaults: Dict[int, Vault] = {
    1: Vault(vid=1, name="Vault-01 (Community)", capacity=6),
    7: Vault(vid=7, name="Vault-07 (Scarcity)", capacity=6),
    13: Vault(vid=13, name="Vault-13 (Isolation)", capacity=1),
}

day = 1
logs: List[str] = []
selected_sid: Optional[int] = None
popup: Optional[Popup] = Popup(*POPUP_SCRIPT[1]) if 1 in POPUP_SCRIPT else None

# RP global
total_rp = 0
rp_history: List[int] = []

# Modes
show_dashboard = False
show_subject_analytics = False
show_activity_log = False
show_upgrade_menu = False
show_internal_report = False

# upgrades purchased
upgrades_owned = {
    "monitoring": False,
    "stabilization": False,
    "transfer_gate": False,
    "deep_report": False,
}

# leak notifications
leaks: List[LeakToast] = []

# ending
game_over = False
ending_name = None
ending_text_lines: List[str] = []

def add_log(line: str):
    logs.append(line)

def open_popup_for_day(d):
    global popup
    if d in POPUP_SCRIPT:
        title, lines = POPUP_SCRIPT[d]
        popup = Popup(title, lines)

def add_leak_for_day(d):
    if d in LEAK_SCRIPT:
        leaks.append(LeakToast(LEAK_SCRIPT[d]))

def apply_upgrade(key: str):
    global total_rp
    if key not in UPGRADES:
        return
    if upgrades_owned[key]:
        add_log(f"Day {day}: UPGRADE already owned: {UPGRADES[key]['title']}")
        return
    cost = UPGRADES[key]["cost"]
    if total_rp < cost:
        add_log(f"Day {day}: Not enough RP for {UPGRADES[key]['title']} ({cost} RP).")
        return
    total_rp -= cost
    upgrades_owned[key] = True
    add_log(f"Day {day}: UPGRADE PURCHASED: {UPGRADES[key]['title']} (-{cost} RP).")

def assign_subject(sid: int, vid: int):
    s = subjects[sid]
    if len(vaults[vid].subjects) >= vaults[vid].capacity:
        add_log(f"Day {day}: SYSTEM: {vaults[vid].name} is FULL.")
        return

    # transfer shock if moving vaults
    if s.vault_id is not None and s.vault_id != vid:
        old = s.vault_id
        if sid in vaults[old].subjects:
            vaults[old].subjects.remove(sid)

        shock = 2 if upgrades_owned["transfer_gate"] else 5
        s.sane = clamp(s.sane - shock, 0, 100)
        s.shock_days = 2
        add_log(f"Day {day}: TRANSFER SHOCK Subject-{sid:02d} (-{shock} SANE).")

    if s.vault_id == vid:
        return

    vaults[vid].subjects.append(sid)
    s.vault_id = vid
    add_log(f"Day {day}: Assigned Subject-{sid:02d} -> Vault-{vid}.")

def unassign_subject(sid: int):
    s = subjects[sid]
    if s.vault_id is None:
        return
    old = s.vault_id
    if sid in vaults[old].subjects:
        vaults[old].subjects.remove(sid)
    s.vault_id = None
    add_log(f"Day {day}: Unassigned Subject-{sid:02d}.")

def apply_intervention(vid: int, key: int):
    global total_rp
    item = INTERVENTIONS[key]
    cost = item["cost"]
    if total_rp < cost:
        add_log(f"Day {day}: RP insufficient for {item['name']} (cost {cost}).")
        return
    total_rp -= cost
    bonus = item["sane_bonus"]
    for sid in vaults[vid].subjects:
        subjects[sid].sane = clamp(subjects[sid].sane + bonus, 0, 100)
    add_log(f"Day {day}: Intervention on Vault-{vid}: {item['name']} (-{cost} RP).")

def set_game_over(name: str, lines: List[str]):
    global game_over, ending_name, ending_text_lines
    game_over = True
    ending_name = name
    ending_text_lines = lines

def end_game_if_day30():
    if compute_hidden_ending_trigger(subjects):
        set_game_over(
            "HIDDEN ENDING: UPRISING",
            [
                "Security feed breach detected across multiple vaults.",
                "Subjects coordinated using maintenance channels.",
                "Door protocols overridden. Control lost.",
                "",
                "CORE-OPS: 'Data collection concluded... unexpectedly.'",
                "ARCHIVE CORE status: COMPROMISED.",
            ],
        )
        add_log("DAY 30: HIDDEN ENDING triggered (UPRISING).")

def next_day():
    global day, total_rp
    if day >= 30:
        return

    if day == 1 and not all_assigned(subjects):
        add_log(f"Day {day}: SYSTEM: Cannot proceed. Unassigned subjects remain.")
        return

    if day >= 2 and not vault13_has_one(vaults):
        add_log(f"Day {day}: SYSTEM: Cannot proceed. Vault-13 requires exactly 1 subject.")
        return

    day += 1
    open_popup_for_day(day)
    add_leak_for_day(day)

    if day in SCRIPTED_V13_LINES:
        add_log(f"Day {day}: {SCRIPTED_V13_LINES[day]}")

    rp_gained_today = 0

    # base RP per vault per day
    base_rp_per_vault = 7 if upgrades_owned["monitoring"] else 5

    for vid, v in vaults.items():
        pop = len(v.subjects)
        decay = sane_decay_by_population(pop)

        # stabilization upgrade reduces decay by 1 (min 0)
        if upgrades_owned["stabilization"]:
            decay = max(0, decay - 1)

        if pop > 0:
            v.vault_rp += base_rp_per_vault
            total_rp += base_rp_per_vault
            rp_gained_today += base_rp_per_vault

        abnormal_today_count = 0
        for sid in v.subjects:
            s = subjects[sid]

            s.sane = clamp(int(s.sane - decay), 0, 100)

            if s.shock_days > 0:
                s.sane = clamp(s.sane - 1, 0, 100)
                s.shock_days -= 1

            s.sane_history.append(s.sane)

            activity = pick_daily_activity(s.sane, s.shock_days)
            s.activities.append((day, s.vault_id, activity))

            if abnormal_from_activity(activity):
                if abnormal_today_count < 2:
                    abnormal_today_count += 1
                    s.abnormal_count += 1

                    v.vault_rp += 5
                    total_rp += 5
                    rp_gained_today += 5

                    add_log(f"Day {day}: ABNORMAL Vault-{vid} Subject-{sid:02d}: Activity={activity}")

    rp_history.append(rp_gained_today)

    if day == 30:
        end_game_if_day30()


# =========================
# LOOP
# =========================
running = True
while running:
    screen.fill(BG)

    # update & draw leaks
    for lk in leaks:
        lk.update()
    leaks = [lk for lk in leaks if not lk.dead]
    for idx, lk in enumerate(leaks[:6]):
        lk.draw(screen, font_small, idx)

    # panels
    for vid, rect in VAULT_RECTS.items():
        draw_panel(screen, rect, f"{vaults[vid].name} [{len(vaults[vid].subjects)}/{vaults[vid].capacity}]", font_title)
        a = avg_sane_of_vault(vaults[vid], subjects)
        draw_text(screen, f"Avg SANE: {a:.1f}", rect.x + 12, rect.y + 42, font, MUTED)
        draw_text(screen, f"Vault RP: {vaults[vid].vault_rp}", rect.x + 12, rect.y + 64, font, MUTED)
        draw_text(screen, "Interventions: 1/2/3 (need RP)", rect.x + 12, rect.y + 92, font_small, MUTED)

    draw_panel(screen, POOL_RECT, "SUBJECT POOL", font_title)
    draw_panel(screen, LOG_RECT, "LOGS", font_title)

    draw_text(screen, f"DAY {day}/30", 40, 25, font_title, WHITE)
    draw_text(screen, f"TOTAL RP: {total_rp}", 170, 25, font_title, YELLOW)
    draw_text(screen, "SPACE NextDay | TAB Dashboard | S Analytics | A Activity | E Export | U Upgrades", 360, 25, font_title, MUTED)

    # warnings
    warn_y = 300
    if day == 1 and not all_assigned(subjects):
        draw_text(screen, "WARNING: Assign ALL subjects to proceed.", 40, warn_y, font_title, RED)
    if day >= 2 and not vault13_has_one(vaults):
        draw_text(screen, "WARNING: Vault-13 requires EXACTLY ONE subject.", 40, warn_y, font_title, RED)

    # draw subjects
    subject_ids = sorted(subjects.keys())
    positions = subject_positions_grid(POOL_RECT, len(subject_ids))
    centers = {}
    for i, sid in enumerate(subject_ids):
        cx, cy = positions[i]
        centers[sid] = (cx, cy)
        draw_subject_circle(screen, subjects[sid], (cx, cy), selected=(selected_sid == sid), font_num=font_num, font_small=font_small)

    # logs
    show = logs[-6:]
    y = LOG_RECT.y + 44
    for line in show:
        draw_text(screen, line[:120], LOG_RECT.x + 12, y, font, WHITE)
        y += 18

    # Upgrades menu overlay
    if show_upgrade_menu:
        overlay = pygame.Rect(120, 120, 910, 420)
        pygame.draw.rect(screen, (8, 8, 10), overlay, border_radius=18)
        pygame.draw.rect(screen, (220, 220, 220), overlay, 2, border_radius=18)
        draw_text(screen, "UPGRADES MENU (Press 1-4 to buy)", overlay.x + 16, overlay.y + 14, font_title, YELLOW)

        keys = ["monitoring", "stabilization", "transfer_gate", "deep_report"]
        yy = overlay.y + 70
        for i, k in enumerate(keys, start=1):
            item = UPGRADES[k]
            owned = upgrades_owned[k]
            status = "OWNED" if owned else f"COST {item['cost']} RP"
            draw_text(screen, f"{i}) {item['title']}  [{status}]", overlay.x + 20, yy, font, WHITE)
            draw_text(screen, f"   - {item['desc']}", overlay.x + 20, yy + 22, font, MUTED)
            yy += 70

        draw_text(screen, "Press U to close", overlay.x + 20, overlay.y + 380, font, MUTED)

    # Internal report overlay (requires deep_report upgrade)
    if show_internal_report and upgrades_owned["deep_report"]:
        overlay = pygame.Rect(120, 120, 910, 420)
        pygame.draw.rect(screen, (8, 8, 10), overlay, border_radius=18)
        pygame.draw.rect(screen, (220, 220, 220), overlay, 2, border_radius=18)
        draw_text(screen, "INTERNAL REPORT (Unlocked)", overlay.x + 16, overlay.y + 14, font_title, YELLOW)

        # compute insights
        sane_all = [s.sane for s in subjects.values() if s.vault_id is not None]
        avg_all = (sum(sane_all) / len(sane_all)) if sane_all else 0
        total_abnormal = sum(s.abnormal_count for s in subjects.values())

        worst_subject = min([s for s in subjects.values() if s.vault_id is not None], key=lambda x: x.sane, default=None)
        worst_text = f"Subject-{worst_subject.sid:02d} (SANE={worst_subject.sane})" if worst_subject else "N/A"

        draw_text(screen, f"System Avg SANE: {avg_all:.1f}", overlay.x + 20, overlay.y + 70, font, WHITE)
        draw_text(screen, f"Total Abnormal Logs: {total_abnormal}", overlay.x + 20, overlay.y + 100, font, WHITE)
        draw_text(screen, f"Worst Subject: {worst_text}", overlay.x + 20, overlay.y + 130, font, WHITE)

        yy = overlay.y + 180
        for vid in [1, 7, 13]:
            a = avg_sane_of_vault(vaults[vid], subjects)
            draw_text(screen, f"Vault-{vid} AvgSANE={a:.1f}  VaultRP={vaults[vid].vault_rp}", overlay.x + 20, yy, font, MUTED)
            yy += 26

        draw_text(screen, "Press R to close", overlay.x + 20, overlay.y + 380, font, MUTED)

    # Popup manual
    if popup and popup.active and not game_over:
        popup.draw(screen, font_title, font)

    # Ending (same as before)
    if day >= 30:
        if game_over:
            overlay = pygame.Rect(120, 120, 910, 420)
            pygame.draw.rect(screen, (5, 5, 8), overlay, border_radius=20)
            pygame.draw.rect(screen, (220, 220, 220), overlay, 2, border_radius=20)
            draw_text(screen, ending_name, overlay.x + 20, overlay.y + 18, font_title, YELLOW)

            yy = overlay.y + 80
            for line in ending_text_lines:
                draw_text(screen, line, overlay.x + 20, yy, font, WHITE)
                yy += 26

            draw_text(screen, "Press ESC to quit.", overlay.x + 20, overlay.y + 380, font, MUTED)
        else:
            overlay = pygame.Rect(170, 160, 800, 330)
            pygame.draw.rect(screen, (5, 5, 8), overlay, border_radius=20)
            pygame.draw.rect(screen, (220, 220, 220), overlay, 2, border_radius=20)
            draw_text(screen, "DAY 30: FINAL CHOICE", overlay.x + 20, overlay.y + 18, font_title, YELLOW)
            draw_text(screen, "Press L = LEAVE the organization", overlay.x + 20, overlay.y + 90, font, WHITE)
            draw_text(screen, "Press C = CONTINUE for the organization", overlay.x + 20, overlay.y + 130, font, WHITE)
            draw_text(screen, "Press ESC to quit.", overlay.x + 20, overlay.y + 260, font, MUTED)

    # events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if popup and popup.active and not game_over:
                popup.active = False
            else:
                mx, my = event.pos
                clicked = None
                for sid, (cx, cy) in centers.items():
                    if point_in_circle(mx, my, cx, cy, 26):
                        clicked = sid
                        break

                if event.button == 1:
                    if clicked is not None:
                        selected_sid = clicked
                    else:
                        if selected_sid is not None and not game_over:
                            for vid, rect in VAULT_RECTS.items():
                                if rect.collidepoint(mx, my):
                                    assign_subject(selected_sid, vid)
                                    break

                if event.button == 3 and selected_sid is not None and not game_over:
                    unassign_subject(selected_sid)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_RETURN:
                if popup and popup.active:
                    popup.active = False

            if not game_over:
                if event.key == pygame.K_SPACE:
                    if popup and popup.active:
                        add_log(f"Day {day}: SYSTEM: close popup to proceed.")
                    else:
                        next_day()

                if event.key == pygame.K_TAB:
                    show_dashboard = not show_dashboard

                if event.key == pygame.K_s:
                    show_subject_analytics = not show_subject_analytics

                if event.key == pygame.K_a:
                    show_activity_log = not show_activity_log

                if event.key == pygame.K_e:
                    export_csv(subjects)
                    popup = Popup("EXPORT COMPLETE", [
                        "Exported: activities.csv",
                        "Exported: sane_history.csv",
                        "Files saved in the same folder as main.py"
                    ])

                if event.key == pygame.K_u:
                    show_upgrade_menu = not show_upgrade_menu

                # upgrade purchase keys 1-4 when menu open
                if show_upgrade_menu:
                    if event.key == pygame.K_1:
                        apply_upgrade("monitoring")
                    if event.key == pygame.K_2:
                        apply_upgrade("stabilization")
                    if event.key == pygame.K_3:
                        apply_upgrade("transfer_gate")
                    if event.key == pygame.K_4:
                        apply_upgrade("deep_report")

                # internal report toggle
                if upgrades_owned["deep_report"]:
                    if event.key == pygame.K_r:
                        show_internal_report = not show_internal_report

                # interventions
                if selected_sid is not None:
                    vid = subjects[selected_sid].vault_id
                    if vid is not None:
                        if event.key == pygame.K_1 and not show_upgrade_menu:
                            apply_intervention(vid, 1)
                        if event.key == pygame.K_2 and not show_upgrade_menu:
                            apply_intervention(vid, 2)
                        if event.key == pygame.K_3 and not show_upgrade_menu:
                            apply_intervention(vid, 3)

            # ending choice
            if day >= 30 and not game_over:
                if event.key == pygame.K_l:
                    set_game_over(
                        "ENDING 1: LEAVE",
                        [
                            "You disconnect from CORE-OPS and walk away.",
                            "The terminal flickers behind you...",
                            "ARCHIVE CORE continues without your hands.",
                            "",
                            "You chose to stop being a part of it."
                        ]
                    )
                    add_log("DAY 30: Ending chosen -> LEAVE.")

                if event.key == pygame.K_c:
                    set_game_over(
                        "ENDING 2: CONTINUE",
                        [
                            "You authorize the next subject batch.",
                            "Performance marked: 'excellent'.",
                            "",
                            "CORE-OPS: 'Humanity will be optimized.'",
                            "New Vaults are being prepared right now."
                        ]
                    )
                    add_log("DAY 30: Ending chosen -> CONTINUE.")

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()