import pgzrun

# Pygame Zero

WIDTH = 800
HEIGHT = 600

import random
import collections

# --- КОНСТАНТИ ТА НАЛАШТУВАННЯ ---
WIDTH = 600
HEIGHT = 650
GRID_SIZE = 9
CELL_SIZE = 60
MARGIN = 30  # Відступ зліва/зверху

# Кольори кульок (RGB)
COLORS = {
    1: (255, 0, 0),      # Червоний
    2: (0, 255, 0),      # Зелений
    3: (0, 0, 255),      # Синій
    4: (255, 255, 0),    # Жовтий
    5: (0, 255, 255),    # Бірюзовий
    6: (255, 0, 255),    # Фіолетовий
    7: (255, 165, 0)     # Помаранчевий
}

COLOR_NAMES = list(COLORS.keys())

# --- ГЛОБАЛЬНІ ЗМІННІ ---
grid = []  # Двовимірний масив поля (0 - пусто, 1-7 - колір)
score = 0
next_balls = [] # Список наступних 3 кульок
selected_ball = None # (row, col) обраної кульки
game_over = False
message = "" # Повідомлення про стан гри (напр. "Хід гравця", "Гра закінчена")
can_move_again = False # Прапорець додаткового ходу

# --- ІНІЦІАЛІЗАЦІЯ ---

def init_game():
    global grid, score, next_balls, game_over, selected_ball, can_move_again
    grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    score = 0
    game_over = False
    selected_ball = None
    can_move_again = False
    message = "Гра почалася!"
    generate_next_balls()
    spawn_balls()

def generate_next_balls():
    global next_balls
    next_balls = [random.choice(COLOR_NAMES) for _ in range(3)]

def get_empty_cells():
    cells = []
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if grid[r][c] == 0:
                cells.append((r, c))
    return cells

def spawn_balls():
    global game_over, message
    empty_cells = get_empty_cells()
    
    # Якщо немає місця для 3 кульок, перевіряємо чи є хоч якісь ходи
    if len(empty_cells) < 3:
        if not has_possible_moves():
            game_over = True
            message = "ГРУ ЗАКІНЧЕНО! Немає ходів."
            return

    # Спавнимо 3 кульки (або стільки, скільки влізе)
    count_to_spawn = min(3, len(empty_cells))
    spawned_coords = []
    
    for _ in range(count_to_spawn):
        if not empty_cells: break
        idx = random.randint(0, len(empty_cells) - 1)
        r, c = empty_cells.pop(idx)
        color = next_balls.pop(0)
        grid[r][c] = color
        spawned_coords.append((r, c))
        
        # Якщо список наступних кульок пустий, генеруємо новий
        if not next_balls:
            generate_next_balls()

    # Перевірка ліній після спавну
    lines_found = check_and_remove_lines()
    
    if lines_found:
        # Якщо лінії зникли при спавні - додаткового ходу немає
        can_move_again = False
        message = "Лінії зникли! Хід комп'ютера."
        # Рекурсивно спавнимо ще, якщо місце є (спрощена логіка: просто чекаємо ходу гравця)
        # У класичних правилах, якщо лінії зникли, хід просто передається гравцю без додаткового ходу.
    else:
        if not game_over:
            message = "Ваш хід!"
            can_move_again = True # Дозволяємо гравцю ходити

# --- ЛОГІКА ГРИ (АЛГОРИТМИ) ---

def find_path(start, end):
    """Пошук шляху алгоритмом BFS (пошук в ширину). Повертає True, якщо шлях існує."""
    if start == end:
        return False
    
    sr, sc = start
    er, ec = end
    
    if grid[sr][sc] == 0 or grid[er][ec] != 0:
        return False # Старт має бути зайнятий, фініш - вільний

    queue = collections.deque([start])
    visited = set([start])
    
    while queue:
        r, c = queue.popleft()
        
        # Сусіди (вгору, вниз, вліво, вправо) - без діагоналей
        neighbors = [
            (r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)
        ]
        
        for nr, nc in neighbors:
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if (nr, nc) not in visited:
                    if grid[nr][nc] == 0: # Вільна клітина
                        if (nr, nc) == end:
                            return True
                        visited.add((nr, nc))
                        queue.append((nr, nc))
    return False

def has_possible_moves():
    """Перевіряє, чи є хоч один можливий хід на полі."""
    balls = []
    empty = []
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if grid[r][c] != 0:
                balls.append((r, c))
            else:
                empty.append((r, c))
    
    # Оптимізація: якщо кульок мало, а пустот багато, шлях майже завжди є.
    # Для повної перевірки треба перебирати всі пари, що довго. 
    # Для спрощення гри вважаємо, що якщо є вільні клітини і кульки, ходи є.
    # Але для суворої перевірки Game Over:
    if not balls or not empty:
        return False
        
    # Перевіряємо лише кілька випадкових пар для швидкості, 
    # або приймаємо, що якщо поле не повне, гравець може щось зробити.
    # У цій реалізації Game Over настає, коли get_empty_cells() поверне 0.
    return len(get_empty_cells()) > 0

def check_and_remove_lines():
    """Перевіряє поле на наявність ліній >= 5. Видаляє їх і нараховує очки."""
    global score
    to_remove = set()
    
    # Напрямки: (dr, dc) -> право, низ, діагональ вниз-право, діагональ вниз-ліво
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            color = grid[r][c]
            if color == 0:
                continue
            
            for dr, dc in directions:
                line = [(r, c)]
                # Шукаємо продовження в одному напрямку
                nr, nc = r + dr, c + dc
                while 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and grid[nr][nc] == color:
                    line.append((nr, nc))
                    nr += dr
                    nc += dc
                
                # Шукаємо продовження в протилежному напрямку (щоб знайти повну лінію)
                # Це потрібно, щоб правильно рахувати лінії, що перетинаються або якщо ми почали з середини
                # Але простіший підхід: сканувати тільки в "позитивних" напрямках від кожної точки
                # і якщо довжина >= 5, додавати в список.
                
                if len(line) >= 5:
                    for coord in line:
                        to_remove.add(coord)

    if to_remove:
        # Підрахунок очок
        count = len(to_remove)
        points = 0
        if count == 5: points = 10
        elif count == 6: points = 12
        elif count == 7: points = 18
        elif count == 8: points = 28
        elif count >= 9: points = 42 # Максимум на полі 9
        
        score += points
        
        # Видалення
        for r, c in to_remove:
            grid[r][c] = 0
            
        return True
    return False

# --- ВЗАЄМОДІЯ КОРИСТУВАЧА ---

def on_mouse_down(pos):
    global selected_ball, game_over, can_move_again, message
    
    if game_over:
        if pos[0] < 150 and pos[1] > HEIGHT - 50:
            init_game() # Кнопка рестарту (умовно по кліку зліва знизу)
        return

    # Перетворення координат миші в координати сітки
    col = (pos[0] - MARGIN) // CELL_SIZE
    row = (pos[1] - MARGIN) // CELL_SIZE

    if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
        clicked_color = grid[row][col]

        # 1. Вибір кульки
        if clicked_color != 0:
            selected_ball = (row, col)
            message = "Оберіть куди перемістити"
            return

        # 2. Переміщення (клік по пустій клітині)
        if clicked_color == 0 and selected_ball:
            start_r, start_c = selected_ball
            
            # Перевірка шляху
            if find_path((start_r, start_c), (row, col)):
                # Виконуємо переміщення
                grid[row][col] = grid[start_r][start_c]
                grid[start_r][start_c] = 0
                selected_ball = None
                
                # Перевірка ліній після ходу гравця
                lines_cleared = check_and_remove_lines()
                
                if lines_cleared:
                    message = "Лінії зникли! Ще один хід!"
                    can_move_again = True
                    # Додатковий хід дозволений, нові кульки не з'являються
                else:
                    # Хід завершено, з'являються нові кульки
                    can_move_again = False
                    message = "Хід комп'ютера..."
                    spawn_balls()
            else:
                message = "Немає шляху!"
                selected_ball = None # Скидаємо виділення при помилці

# --- ВІДМАЛЮВАННЯ ---

def draw():
    screen.fill((30, 30, 30)) # Темно-сірий фон
    
    # 1. Малювання сітки
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            x = MARGIN + c * CELL_SIZE
            y = MARGIN + r * CELL_SIZE
            
            # Фон клітинки (шахматний порядок для краси)
            color_bg = (50, 50, 60) if (r + c) % 2 == 0 else (60, 60, 70)
            screen.draw.filled_rect(Rect(x, y, CELL_SIZE, CELL_SIZE), color_bg)
            
            # Малювання кульки
            val = grid[r][c]
            if val != 0:
                center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
                radius = CELL_SIZE // 2 - 4
                screen.draw.filled_circle(center, radius, COLORS[val])
                
                # Блік для об'єму
                screen.draw.filled_circle((center[0]-5, center[1]-5), radius//3, (255, 255, 255, 100))

                # Підсвітка вибраної кульки
                if selected_ball == (r, c):
                    screen.draw.circle(center, radius + 2, (255, 255, 255))

    # 2. Інтерфейс (Рахунок та Наступні кульки)
    ui_y = MARGIN + GRID_SIZE * CELL_SIZE + 20
    
    # Текст рахунку
    screen.draw.text(f"Рахунок: {score}", (MARGIN, ui_y), fontsize=30, color=(255, 255, 255))
    
    # Текст повідомлення
    msg_color = (255, 200, 0) if "комп'ютера" in message else (200, 255, 200)
    screen.draw.text(message, (MARGIN, ui_y + 40), fontsize=20, color=msg_color)
    
    if game_over:
        screen.draw.text("ГРА ЗАКІНЧЕНА! Клікніть зліва знизу для рестарту", (MARGIN, ui_y + 70), fontsize=20, color=(255, 100, 100))

    # Малювання наступних 3 кульок
    next_x = WIDTH - 200
    screen.draw.text("Наступні:", (next_x, ui_y), fontsize=20, color=(200, 200, 200))
    for i, color_id in enumerate(next_balls):
        cx = next_x + 20 + i * 40
        cy = ui_y + 25
        screen.draw.filled_circle((cx, cy), 15, COLORS[color_id])

# --- ЗАПУСК ---
init_game()

pgzrun.go()
