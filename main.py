import pygame
import sys
import math
import random 

pygame.init()

# -------------------------
# CONFIGURACIÓN
# -------------------------

WIDTH, HEIGHT = 1021, 509
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Grafo Navegable Transmilenio")

clock = pygame.time.Clock()

# -------------------------
# CARGAR IMÁGENES
# -------------------------
map_image = pygame.image.load("Fondo_juego.jpg")

sprite_down = pygame.image.load("Sprite-abajo.png")
sprite_up = pygame.image.load("Sprite-arriba.png")
sprite_right = pygame.image.load("Sprite-der.png")
sprite_left = pygame.image.load("Sprite-izq.png")

idle_down_img = pygame.image.load("Sprite-quieto.png")
idle_up_img = pygame.image.load("Sprite-quieto.png")
idle_right_img = pygame.image.load("Sprite-quieto.png")
idle_left_img = pygame.image.load("Sprite-quieto.png")


def cortar_sprites(sheet):
    frames = []
    w = sheet.get_width() // 4
    h = sheet.get_height()
    for i in range(4):
        frame = sheet.subsurface((i * w, 0, w, h))
        frames.append(frame)
    return frames

walk_down = cortar_sprites(sprite_down)
walk_up = cortar_sprites(sprite_up)
walk_right = cortar_sprites(sprite_right)
walk_left = cortar_sprites(sprite_left)

SPRITE_WIDTH = walk_down[0].get_width()
SPRITE_HEIGHT = walk_down[0].get_height()

# -------------------------
# NODOS DEL GRAFO
# -------------------------

nodes = {
    "Portal Norte": (123, 104),
    "Toberin": (165, 104),
    "Calle85": (360, 104),
    "Flores": (528, 104),
    "AVjimenez": (799, 104),
    "Unacional": (598, 208),
    "AvDorado": (720, 208),
    "Ricaute": (792, 208),
    "CiudadU": (651, 348),
    "LasNieves": (773, 47),
    "Portal20": (1007, 47),
    "PortalDorado": (651, 448),
    "PortalAmericas": (881, 453),
    "Portalsur": (982, 452),
    "PortalTunal": (987, 243),
    "Portalsuba": (62, 444),
    "Portal80": (224, 471),
    "Carrera47": (259, 270),
    "EscuelaMilitar": (284, 242),
    "Niza": (62, 274),
    "Lacastellana": (277, 168),
}

edges = {
    "Portal Norte": ["Toberin"],
    "Toberin": ["Portal Norte","Calle85","Lacastellana"],
    "Calle85": ["Portal Norte","Toberin", "Flores"],
    "Flores": ["Calle85","AVjimenez"],
    "AVjimenez": ["Flores","PortalTunal","CiudadU","Ricaute","LasNieves"],
    "PortalTunal": ["AVjimenez"],
    "Portalsuba": ["Niza"],
    "Niza": ["Portalsuba","EscuelaMilitar"],
    "Lacastellana": ["Toberin","Unacional"],
    "PortalAmericas": ["Ricaute"],
    "Unacional": ["EscuelaMilitar","AvDorado","Lacastellana"],
    "EscuelaMilitar": ["Portalsuba","Carrera47","Unacional"],
    "Ricaute": ["AvDorado","PortalAmericas","AVjimenez","Portalsur"],
    "AvDorado": ["Unacional","Ricaute"],
    "Carrera47": ["EscuelaMilitar","Portal80"],
    "Portal80": ["Carrera47"],
    "LasNieves": ["AVjimenez","Portal20","CiudadU"],
    "Portal20": ["LasNieves"],
    "PortalDorado": ["CiudadU"],
    "CiudadU": ["PortalDorado","LasNieves"],
    "Portalsur": ["Ricaute"],
}

# -------------------------
# AVATAR 
# -------------------------


portal_nodes = [name for name in nodes.keys() if "Portal" in name]

if "LasNieves" not in portal_nodes:
    portal_nodes.append("LasNieves") 


if portal_nodes:
    start_node = random.choice(portal_nodes)
else:

    start_node = "LasNieves" 


player_pos = list(nodes[start_node])
current_node = start_node

speed = 2
direction = "down" 
frame = 0 
animation_timer = 0
ANIMATION_SPEED = 8 


def move_towards(target):
    x, y = player_pos
    tx, ty = target
    dx = tx - x
    dy = ty - y
    dist = (dx*dx + dy*dy)**0.5

    if dist < 2:
        return True

    angle = math.atan2(dy, dx)
    angle_deg = math.degrees(angle)
    
    global direction
    if -45 <= angle_deg < 45:
        direction = "right"
    elif 45 <= angle_deg < 135:
        direction = "down"
    elif 135 <= angle_deg <= 180 or -180 <= angle_deg < -135:
        direction = "left"
    else:
        direction = "up"
        
    player_pos[0] += speed * (dx/dist)
    player_pos[1] += speed * (dy/dist)
    return False

def get_current_sprite():
    """Selecciona el sprite actual basado en la dirección y el estado de movimiento."""
    global frame
    
    if moving_to:
        if direction == "down":
            sprite_list = walk_down
        elif direction == "up":
            sprite_list = walk_up
        elif direction == "right":
            sprite_list = walk_right
        elif direction == "left":
            sprite_list = walk_left
        
        frame = (animation_timer // ANIMATION_SPEED) % len(sprite_list)
        return sprite_list[frame]
        
    else:
        if direction == "down":
            return idle_down_img
        elif direction == "up":
            return idle_up_img
        elif direction == "right":
            return idle_right_img
        elif direction == "left":
            return idle_left_img
        
    return idle_down_img

# -------------------------
# LOOP PRINCIPAL
# -------------------------

moving_to = None

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                print(f"Entrando a {current_node}")
                
                img = pygame.Surface((WIDTH, HEIGHT))
                img.fill((0, 0, 0))
                font = pygame.font.SysFont(None, 80)
                text = font.render(f"Sitio: {current_node}", True, (255,255,255))
                text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2)) 
                img.blit(text, text_rect)
                screen.blit(img, (0,0))
                pygame.display.update()
                pygame.time.wait(1500)

    # ------------------------------------
    # LÓGICA DE MOVIMIENTO
    # ------------------------------------
    keys = pygame.key.get_pressed()
    
    if not moving_to:
        # ====== LAS NIEVES ======
        if current_node == "LasNieves":
            if keys[pygame.K_DOWN]:
                moving_to = "AVjimenez"
                direction = "down"

            elif keys[pygame.K_LEFT]:
                moving_to = "CiudadU"
                direction = "left"

            elif keys[pygame.K_RIGHT]:
                moving_to = "Portal20"
                direction = "right"
                
        # ====== RICAUTE ======
        elif current_node == "Ricaute":
            if keys[pygame.K_UP]:
                moving_to = "AVjimenez"
                direction = "up"

            elif keys[pygame.K_LEFT]:
                moving_to = "AvDorado"
                direction = "left"

            elif keys[pygame.K_DOWN]:
                moving_to = "PortalAmericas"
                direction = "down"

            elif keys[pygame.K_RIGHT]:
                moving_to = "Portalsur"
                direction = "right"

        # ====== UNACIONAL ======
        elif current_node == "Unacional":
            if keys[pygame.K_UP]:
                moving_to = "Lacastellana"
                direction = "up"

            elif keys[pygame.K_DOWN]:
                moving_to = "EscuelaMilitar" 
                direction = "down"

            elif keys[pygame.K_RIGHT]:
                moving_to = "AvDorado"
                direction = "right"

            elif keys[pygame.K_LEFT]:
                moving_to = "EscuelaMilitar" 
                direction = "left"

        # ====== ESCUELA MILITAR ======
        elif current_node == "EscuelaMilitar":
            if keys[pygame.K_UP]:
                moving_to = "Lacastellana"
                direction = "up"

            elif keys[pygame.K_DOWN]:
                moving_to = "Carrera47"
                direction = "down"

            elif keys[pygame.K_LEFT]:
                moving_to = "Niza"
                direction = "left"

            elif keys[pygame.K_RIGHT]:
                moving_to = "Unacional"
                direction = "right"

        # ====== JIMENEZ (AVjimenez) ======
        elif current_node == "AVjimenez":
            if keys[pygame.K_UP]:
                moving_to = "LasNieves"
                direction = "up"

            elif keys[pygame.K_DOWN]:
                moving_to = "Ricaute"
                direction = "down"

            elif keys[pygame.K_LEFT]:
                moving_to = "Flores"
                direction = "left"

            elif keys[pygame.K_RIGHT]:
                moving_to = "PortalTunal"
                direction = "right"

        # ====== RESTO DE NODOS (NORMAL) ======
        else:
            # UP
            if keys[pygame.K_UP]:
                best_node = None
                for n in edges.get(current_node, []):
                    if nodes[n][1] < nodes[current_node][1]:
                        best_node = n
                        break 
                if best_node:
                    moving_to = best_node
                    direction = "up"
            
            # DOWN
            elif keys[pygame.K_DOWN]:
                best_node = None
                for n in edges.get(current_node, []):
                    if nodes[n][1] > nodes[current_node][1]:
                        best_node = n
                        break
                if best_node:
                    moving_to = best_node
                    direction = "down"

            # LEFT
            elif keys[pygame.K_LEFT]:
                best_node = None
                for n in edges.get(current_node, []):
                    if nodes[n][0] < nodes[current_node][0]:
                        best_node = n
                        break
                if best_node:
                    moving_to = best_node
                    direction = "left"

            # RIGHT
            elif keys[pygame.K_RIGHT]:
                best_node = None
                for n in edges.get(current_node, []):
                    if nodes[n][0] > nodes[current_node][0]:
                        best_node = n
                        break
                if best_node:
                    moving_to = best_node
                    direction = "right"


    if moving_to:
        animation_timer += 1 
        reached = move_towards(nodes[moving_to])
        if reached:
            current_node = moving_to
            moving_to = None
            animation_timer = 0
            frame = 0
    else:
        pass



    
    screen.blit(map_image, (0, 0))

    current_sprite = get_current_sprite()
    
    sprite_x = int(player_pos[0] - SPRITE_WIDTH // 2)
    sprite_y = int(player_pos[1] - SPRITE_HEIGHT // 2)

    screen.blit(current_sprite, (sprite_x, sprite_y))

    pygame.display.flip()

    clock.tick(60)

