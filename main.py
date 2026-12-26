# Voice announcement using Windows speech
import subprocess

def speak(text):
    subprocess.Popen(["powershell", "-Command", f"Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')"], creationflags=subprocess.CREATE_NO_WINDOW)

import pygame
import heapq

# Window and grid setup
pygame.init()

CELL = 52
COLS, ROWS = 18, 12
screen = pygame.display.set_mode((COLS * CELL + 300, ROWS * CELL))
pygame.display.set_caption("Hospital Medicine Delivery Robot")
font = pygame.font.SysFont(None, 26)
small = pygame.font.SysFont(None, 22)
clock = pygame.time.Clock()

# Walls of each room (gaps in walls are doors)
walls = set()
walls |= {(5, 0), (5, 1), (5, 3), (5, 4)}              # Pharmacy
walls |= {(0, 4), (1, 4), (3, 4), (4, 4)}
walls |= {(11, 0), (11, 1), (11, 3), (11, 4)}          # Emergency Ward
walls |= {(11, 5), (12, 5), (13, 5), (15, 5), (16, 5), (17, 5)}
walls |= {(11, 7), (12, 7), (13, 7), (15, 7), (16, 7), (17, 7)}  #General Ward
walls |= {(11, 8), (11, 10), (11, 11)}
walls |= {(0, 7), (1, 7), (2, 7), (4, 7), (5, 7), (6, 7)}        # ICU
walls |= {(6, 8), (6, 9), (6, 11)}
walls |= {(8, 4), (8, 8), (9, 8)}                      # Corridor

pharmacy = (1, 1)
robot = (0, 6)

# Patients with position, priority and ward
patients = [

    {"name": "Ali", "pos": (16, 2), "priority": "Emergency", "ward": "Emergency"},
    {"name": "Fatima", "pos": (13, 4), "priority": "Urgent", "ward": "Emergency"},
 
    {"name": "Ahmed", "pos": (2, 10), "priority": "Urgent", "ward": "ICU"},
    
    {"name": "Sara", "pos": (16, 8), "priority": "Normal", "ward": "General"},
    {"name": "Bilal", "pos": (13, 11), "priority": "Normal", "ward": "General"},
    {"name": "Zain", "pos": (16, 10), "priority": "Urgent", "ward": "General"},
]

# Manhattan distance, used by A_
def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# A_ algorithm: finds the shortest path avoiding walls
def astar(start, goal, blocked=None):
    open_list = [(0, start)]
    came_from = {start: None}
    cost = {start: 0}
    while open_list:
        _, current = heapq.heappop(open_list)
        if current == goal:
            break
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nxt = (current[0] + dx, current[1] + dy)
            if not (0 <= nxt[0] < COLS and 0 <= nxt[1] < ROWS):
                continue
            if nxt in walls:
                continue
            new_cost = cost[current] + (6 if blocked and nxt in blocked else 1)
            if nxt not in cost or new_cost < cost[nxt]:
                cost[nxt] = new_cost
                heapq.heappush(open_list, (new_cost + heuristic(nxt, goal), nxt))
                came_from[nxt] = current
    path, current = [], goal
    while current is not None:
        path.append(current)
        current = came_from.get(current)
    path.reverse()
    return path

# Delivery queue sorted by priority, pharmacy first, dock last
order = {"Emergency": 0, "Urgent": 1, "Normal": 2}
queue = sorted(patients, key=lambda p: order[p["priority"]])
queue.insert(0, {"name": "Pharmacy", "pos": (2, 2)})
queue.append({"name": "Charging Dock", "pos": (0, 6)})
print("Delivery order:", [p["name"] for p in queue])

target_index = 0
delivered = set()
path = astar(tuple(robot), queue[0]["pos"])

# Moving people (axis 0 = left-right, axis 1 = up-down) 
dock_pos = (0, 6)
obstacles = [
    {"pos": [7, 6], "dir": 1, "axis": 0, "min": 6, "max": 9},
    {"pos": [10, 3], "dir": 1, "axis": 1, "min": 2, "max": 4},
    {"pos": [10, 10], "dir": 1, "axis": 0, "min": 7, "max": 14},
    {"pos": [5, 6], "dir": 1, "axis": 0, "min": 2, "max": 8},
]
last_obstacle_move = pygame.time.get_ticks()
path_index = 1
last_move = pygame.time.get_ticks()
status = "Going to Pharmacy to pick up medicine" if queue[target_index]["name"] == "Pharmacy" else "Returning to charging dock" if queue[target_index]["name"] == "Charging Dock" else f"Delivering to {queue[target_index]['name']}"
reroute_until = 0
battery = 100
paused = False
last_charge = 0

def room(x, y, w, h, color, label):
    pygame.draw.rect(screen, color, (x * CELL, y * CELL, w * CELL, h * CELL))
    img = font.render(label, True, (40, 40, 40))
    screen.blit(img, (x * CELL + 8, y * CELL + 6))

running = True

# Main loop
while running:
   # Keys: R = restart, Space = pause
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            robot = (0, 6)
            target_index = 0
            delivered = set()
            battery = 100
            path = astar(tuple(robot), queue[0]["pos"])
            path_index = 1
            reroute_until = 0
            status = "Going to Pharmacy to pick up medicine"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            paused = not paused
    now = pygame.time.get_ticks()

    # Move people every 0.8 seconds
    if now - last_obstacle_move > 800 and not paused:
        last_obstacle_move = now
        for obs in obstacles:
                nxt = list(obs["pos"])
                nxt[obs["axis"]] += obs["dir"]
                if any(other is not obs and other["pos"] == nxt for other in obstacles):
                    obs["dir"] *= -1
                else:
                    obs["pos"] = nxt
                    if obs["pos"][obs["axis"]] >= obs["max"] or obs["pos"][obs["axis"]] <= obs["min"]:
                        obs["dir"] *= -1

    # Move robot one step every 0.3 seconds
    if target_index < len(queue) and now - last_move > 300 and not paused:
        last_move = now
        if path_index < len(path):

            # Person blocking the path, so find a new route
            blocked = {tuple(obs["pos"]) for obs in obstacles}
            ahead = [tuple(p) for p in path[path_index:path_index + 2]]
            if any(tile in blocked for tile in ahead):
                new_path = astar(tuple(robot), queue[target_index]["pos"], blocked)
                if new_path and len(new_path) > 1:
                   
                    path = new_path
                    print("New path length:", len(new_path) if new_path else 0)
                    path_index = 1
                print("Obstacle detected, replanning path")
                reroute_until = now + 1500
                last_move = now + 700
               
            else:
                robot = list(path[path_index])
                battery -= 1
                path_index += 1
        else:
             # Reached target: pick up or deliver, then go to next
            done = queue[target_index]
            if done["name"] == "Pharmacy":
                print("Picked up medicine from Pharmacy")
                status = "Picked up medicine from Pharmacy"
                last_move = now + 2000
            else:
                delivered.add(done["name"])
                print("Medicine delivered to", done["name"])
            target_index += 1

            # All deliveries done, charge battery at the dock
            if target_index < len(queue):
                nxt = queue[target_index]
                if done["name"] == "Pharmacy":
                    status = f"Medicine picked up - Delivering to {nxt['name']}"
                    speak(status)
                else:
                    status = "Returning to charging dock" if nxt["name"] == "Charging Dock" else f"Delivering to {nxt['name']}"
                    speak(status)
                path = astar(tuple(robot), nxt["pos"])
                path_index = 1
            else:
                path = []
    if target_index >= len(queue):
        if battery < 100 and pygame.time.get_ticks() - last_charge > 500:
            battery += 1
            last_charge = pygame.time.get_ticks()
        if battery >= 100:
            status = "Delivered - Battery full"
        else:
            status = f"Delivered - Charging... {battery}%"
    screen.fill((225, 232, 238))  # Corridor floor



    room(0, 0, 5, 4, (205, 240, 210), "PHARMACY")
    room(12, 0, 6, 5, (255, 220, 220), "EMERGENCY WARD")
    room(12, 8, 6, 4, (215, 235, 255), "GENERAL WARD")
    room(0, 8, 6, 4, (255, 240, 205), "ICU")
    img = font.render("CORRIDOR", True, (90, 100, 110))
    screen.blit(img, (7 * CELL, 5 * CELL + 12))

# Grid lines
    for x in range(COLS):
        for y in range(ROWS):
            pygame.draw.rect(screen, (200, 210, 218),
                            (x * CELL, y * CELL, CELL, CELL), 1)

# Planned path
    for step in path:
        pygame.draw.circle(screen, (255, 190, 0),
                        (step[0] * CELL + 25, step[1] * CELL + 25), 7)

# Walls
    for wx, wy in walls:
        pygame.draw.rect(screen, (80, 90, 100),
                        (wx * CELL, wy * CELL, CELL, CELL))

# Pharmacy cross sign
    pygame.draw.rect(screen, (0, 160, 0), (pharmacy[0] * CELL + 18, pharmacy[1] * CELL + 8, 14, 34))
    pygame.draw.rect(screen, (0, 160, 0), (pharmacy[0] * CELL + 8, pharmacy[1] * CELL + 18, 34, 14))

# Patients on beds (grey blanket = delivered)
    colors = {"Emergency": (220, 0, 0), "Urgent": (255, 140, 0), "Normal": (0, 170, 120)}
    for p in patients:
        x, y = p["pos"][0] * CELL, p["pos"][1] * CELL
        pygame.draw.rect(screen, (255, 255, 255), (x + 4, y + 10, 42, 30), border_radius=6)
        blanket = (150, 150, 150) if p["name"] in delivered else colors[p["priority"]]
        pygame.draw.rect(screen, blanket, (x + 4, y + 24, 42, 16), border_radius=6)
        pygame.draw.circle(screen, (245, 205, 170), (x + 15, y + 19), 8)
        img = small.render(p["name"], True, (30, 30, 30))
        screen.blit(img, (x + 25 - img.get_width() // 2, y + 40))

# Charging dock
    dock_x = dock_pos[0] * CELL
    dock_y = dock_pos[1] * CELL
    pygame.draw.rect(screen, (50, 55, 65), (dock_x + 4, dock_y + 4, 42, 42), border_radius=8)
    pygame.draw.circle(screen, (250, 200, 40), (dock_x + 25, dock_y + 25), 11)
    pygame.draw.circle(screen, (50, 55, 65), (dock_x + 25, dock_y + 25), 5)
    dock_img = small.render("Charging Dock", True, (30, 30, 30))
    pygame.draw.rect(screen, (255, 255, 255), (2, dock_y - 18, dock_img.get_width() + 6, 16))
    screen.blit(dock_img, (5, dock_y - 16))

# Moving people
    shirt_colors = [(70, 130, 200), (240, 160, 60), (120, 180, 90), (160, 90, 200)]
    for i, nurse in enumerate(obstacles):
        center_x = nurse["pos"][0] * CELL + 25
        center_y = nurse["pos"][1] * CELL + 25
        shirt = shirt_colors[i % 4]
        pygame.draw.circle(screen, (255, 205, 160), (center_x, center_y - 11), 7)
        pygame.draw.rect(screen, shirt, (center_x - 8, center_y - 3, 16, 14), border_radius=6)
        pygame.draw.line(screen, (60, 60, 60), (center_x - 4, center_y + 11), (center_x - 5, center_y + 19), 3)
        pygame.draw.line(screen, (60, 60, 60), (center_x + 4, center_y + 11), (center_x + 5, center_y + 19), 3)

   # Robot (red cross box = carrying medicine)
    rx, ry = robot[0] * CELL + 25, robot[1] * CELL + 25
    pygame.draw.circle(screen, (30, 30, 30), (rx - 14, ry + 16), 8)
    pygame.draw.circle(screen, (30, 30, 30), (rx + 14, ry + 16), 8)
    pygame.draw.rect(screen, (0, 120, 215), (rx - 18, ry - 20, 36, 36), border_radius=10)
    pygame.draw.circle(screen, (255, 255, 255), (rx - 8, ry - 6), 5)
    pygame.draw.circle(screen, (255, 255, 255), (rx + 8, ry - 6), 5)
    pygame.draw.rect(screen, (255, 255, 255), (rx - 9, ry + 6, 18, 5), border_radius=2)
    if 1 <= target_index <= 6:
        pygame.draw.rect(screen, (255, 255, 255), (rx - 10, ry - 34, 20, 14), border_radius=2)
        pygame.draw.line(screen, (220, 40, 40), (rx, ry - 32), (rx, ry - 22), 3)
        pygame.draw.line(screen, (220, 40, 40), (rx - 5, ry - 27), (rx + 5, ry - 27), 3)

    if pygame.time.get_ticks() < reroute_until:
        img = font.render("Person ahead! Rerouting...", True, (200, 30, 30))
    else:
        img = font.render(status, True, (20, 60, 120))
    msg_x = (COLS * CELL - img.get_width()) // 2
    pygame.draw.rect(screen, (255, 255, 255), (msg_x - 5, 2, img.get_width() + 10, 26), border_radius=6)
    screen.blit(img, (msg_x, 5))
    if paused:
        pause_img = font.render("PAUSED", True, (255, 255, 255))
        pygame.draw.rect(screen, (200, 30, 30), ((COLS * CELL) // 2 - 55, 35, 110, 30), border_radius=6)
        screen.blit(pause_img, ((COLS * CELL) // 2 - pause_img.get_width() // 2, 40))
    batt_img = font.render(f"Battery: {battery}%", True, (20, 60, 120))
    pygame.draw.rect(screen, (255, 255, 255), (5, 2, batt_img.get_width() + 10, 26))
    screen.blit(batt_img, (10, 5))

    # Patient checklist panel
    pygame.draw.rect(screen, (30, 30, 40), (COLS * CELL, 0, 300, ROWS * CELL))
    title = font.render("Patients", True, (255, 255, 255))
    screen.blit(title, (COLS * CELL + 15, 15))
    for i, p in enumerate(patients):
        name = p["name"]
        done = name in delivered
        y = 60 + i * 40
        box_color = (0, 220, 0) if done else (200, 200, 200)
        pygame.draw.rect(screen, box_color, (COLS * CELL + 15, y + 4, 16, 16), 2)
        if done:
            pygame.draw.line(screen, (0, 220, 0), (COLS * CELL + 17, y + 12), (COLS * CELL + 22, y + 18), 3)
            pygame.draw.line(screen, (0, 220, 0), (COLS * CELL + 22, y + 18), (COLS * CELL + 30, y + 6), 3)
        text_color = (0, 220, 0) if done else (255, 255, 255)
        text = font.render(name, True, text_color)
        screen.blit(text, (COLS * CELL + 40, y))
    done_count = sum(1 for p in patients if p["name"] in delivered)
    count_text = font.render(f"Delivered: {done_count}/6", True, (255, 255, 0))
    screen.blit(count_text, (COLS * CELL + 15, 320))
    pygame.display.update()
    clock.tick(30)

pygame.quit()