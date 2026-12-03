import pygame
import sys
import copy

# =============================== ===========
# 1. НАСТРОЙКИ ИГРЫ
# ==========================================
WIDTH, HEIGHT = 800, 600
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (50, 50, 50)
LIGHT_GRAY = (150, 150, 150)
PURPLE = (200, 100, 255)


class Item:
    def __init__(self, item_id, name, color):
        self.item_id = item_id
        self.name = name
        self.color = color

class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, item_id, amount=1):
        self.items[item_id] = self.items.get(item_id, 0) + amount

    def remove(self, item_id, amount=1):
        if item_id in self.items and self.items[item_id] >= amount:
            self.items[item_id] -= amount
            if self.items[item_id] == 0:
                del self.items[item_id]
            return True
        return False

    def has(self, item_id, amount=1):
        return self.items.get(item_id, 0) >= amount
def trade_items(player_inv, npc_inv, player_gives_id, npc_gives_id):
    if not player_inv.has(player_gives_id) or not npc_inv.has(npc_gives_id):
        return False, "Ошибка: нет нужного предмета!"

    player_backup = copy.deepcopy(player_inv.items)
    npc_backup = copy.deepcopy(npc_inv.items)

    try:
        player_inv.remove(player_gives_id)
        npc_inv.remove(npc_gives_id)
        player_inv.add(npc_gives_id)
        npc_inv.add(player_gives_id)
        return True, f"Обмен успешен! Вы отдали {player_gives_id} и получили {npc_gives_id}."
    except Exception as e:
        player_inv.items = player_backup
        npc_inv.items = npc_backup
        return False, f"Ошибка: {e}"

# ==========================================
# 4. ИНИЦИАЛИЗАЦИЯ
# ==========================================
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Курсовая: Инвентарь и Обмен")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)
small_font = pygame.font.SysFont("Arial", 16)

items_db = {
    "sword": Item("sword", "Меч", (200, 200, 200)),
    "potion": Item("potion", "Зелье", (255, 100, 100)),
    "gold": Item("gold", "Золото", (255, 215, 0))
}

player_pos = [400, 300]
player_speed = 5
player_inv = Inventory()

map_items = [
    (200, 200, "sword"),
    (600, 200, "potion"),
    (400, 500, "gold")
]

npc_pos = [100, 500]
npc_inv = Inventory()
npc_inv.add("potion", 5)
npc_inv.add("sword", 2)  # Теперь у NPC есть и мечи

message = "Подойди к предмету (E) или к NPC (T)"
message_color = WHITE
show_trade_menu = False

# ==========================================
# 5. ИГРОВОЙ ЦИКЛ
# ==========================================
running = True
while running:
    screen.fill(GRAY)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                show_trade_menu = False
                message = "Подойди к предмету (E) или к NPC (T)"
                message_color = WHITE

            # Подбор (E)
            if event.key == pygame.K_e:
                for i, (ix, iy, item_id) in enumerate(map_items):
                    if abs(player_pos[0] - ix) < 40 and abs(player_pos[1] - iy) < 40:
                        player_inv.add(item_id)
                        map_items.pop(i)
                        message = f"Подобрано: {items_db[item_id].name}"
                        message_color = GREEN
                        break

            # Меню NPC (T)
            if event.key == pygame.K_t:
                if abs(player_pos[0] - npc_pos[0]) < 60 and abs(player_pos[1] - npc_pos[1]) < 60:
                    show_trade_menu = True
                    message = "Выберите вариант обмена (1 или 2)"
                    message_color = YELLOW
                else:
                    message = "Слишком далеко от NPC!"
                    message_color = RED

            # Логика обмена в меню
            if show_trade_menu:
                # Вариант 1: Обменять Меч на Зелье (если есть меч)
                if event.key == pygame.K_1:
                    if player_inv.has("sword"):
                        success, msg = trade_items(player_inv, npc_inv, "sword", "potion")
                        message = msg
                        message_color = GREEN if success else RED
                    else:
                        message = "У вас нет Меча для обмена!"
                        message_color = RED
                
                # Вариант 2: Обменять Зелье на Меч (если есть зелье)
                if event.key == pygame.K_2:
                    if player_inv.has("potion"):
                        success, msg = trade_items(player_inv, npc_inv, "potion", "sword")
                        message = msg
                        message_color = GREEN if success else RED
                    else:
                        message = "У вас нет Зелья для обмена!"
                        message_color = RED

    # Движение
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]: player_pos[0] -= player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]: player_pos[0] += player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w]: player_pos[1] -= player_speed
    if keys[pygame.K_DOWN] or keys[pygame.K_s]: player_pos[1] += player_speed

    player_pos[0] = max(0, min(WIDTH, player_pos[0]))
    player_pos[1] = max(0, min(HEIGHT, player_pos[1]))

    # ==========================================
    # 6. ОТРИСОВКА
    # ==========================================
    for ix, iy, item_id in map_items:
        pygame.draw.rect(screen, items_db[item_id].color, (ix-10, iy-10, 20, 20))

    # NPC
    pygame.draw.rect(screen, RED, (npc_pos[0]-20, npc_pos[1]-20, 40, 40))
    npc_text = font.render("NPC", True, WHITE)
    screen.blit(npc_text, (npc_pos[0]-15, npc_pos[1]-45))

    # Игрок
    pygame.draw.rect(screen, GREEN, (player_pos[0]-15, player_pos[1]-15, 30, 30))

    # UI
    pygame.draw.rect(screen, BLACK, (10, 10, 250, 200))
    pygame.draw.rect(screen, WHITE, (10, 10, 250, 200), 2)
    
    inv_title = font.render("ВАШ ИНВЕНТАРЬ:", True, YELLOW)
    screen.blit(inv_title, (20, 20))
    
    y_offset = 50
    if not player_inv.items:
        empty_text = small_font.render("Пусто. Соберите предметы (E)", True, LIGHT_GRAY)
        screen.blit(empty_text, (20, y_offset))
    else:
        for item_id, count in player_inv.items.items():
            text = font.render(f"- {items_db[item_id].name} x{count}", True, WHITE)
            screen.blit(text, (20, y_offset))
            y_offset += 25

    # Меню обмена
    if show_trade_menu:
        pygame.draw.rect(screen, BLACK, (250, 200, 300, 180))
        pygame.draw.rect(screen, YELLOW, (250, 200, 300, 180), 2)
        
        trade_title = font.render("ОБМЕН С NPC", True, YELLOW)
        screen.blit(trade_title, (340, 210))
        
        opt1 = small_font.render("1. Отдать Меч -> Получить Зелье", True, WHITE)
        screen.blit(opt1, (260, 250))
        
        opt2 = small_font.render("2. Отдать Зелье -> Получить Меч", True, WHITE)
        screen.blit(opt2, (260, 280))
        
        npc_info = small_font.render(f"У NPC: Зелье x{npc_inv.items.get('potion', 0)}, Меч x{npc_inv.items.get('sword', 0)}", True, LIGHT_GRAY)
        screen.blit(npc_info, (260, 320))

    # Сообщения
    msg_text = font.render(message, True, message_color)
    screen.blit(msg_text, (20, HEIGHT - 40))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()