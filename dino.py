import pygame
import sys
import random
import os

pygame.init()

WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dino Runner - Trash Talk Edition")
clock = pygame.time.Clock()

base_path = os.path.dirname(__file__)
hs_file_path = os.path.join(base_path, "highscore.txt")

def get_high_score():
    if os.path.exists(hs_file_path):
        with open(hs_file_path, "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

def save_high_score(new_hp):
    with open(hs_file_path, "w") as f:
        f.write(str(new_hp))

def load_img(name, size):
    path = os.path.join(base_path, name)
    if os.path.exists(path):
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, size)
    return None

desert_bg = load_img('desert.png', (800, 400))
dino_img = load_img('dino.png', (50, 50))
cactus_img = load_img('cactus.png', (35, 50))

# Variables
dino_rect = dino_img.get_rect(midbottom=(100, 300)) if dino_img else pygame.Rect(100, 250, 50, 50)
velocity_y, gravity, jump_strength = 0, 0.8, -15
is_on_ground = True
cactus_list = []
spawn_timer = 0
game_active = True
score = 0
high_score = get_high_score()
current_speed = 8

# --- NOUVEAU : TRASH TALK ---
messages_perdu = [
    "Hahaha t'as perdu !",
    "C'est tout ce que tu sais faire ?",
    "Même ma grand-mère saute plus haut !",
    "Nul. Zéro. Pointé.",
    "Le cactus a gagné, encore...",
    "Essaye encore, perdant !"
]
message_actuel = ""

font = pygame.font.SysFont("Arial", 22, bold=True)

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.key == pygame.K_SPACE:
                if game_active and is_on_ground:
                    velocity_y = jump_strength
                    is_on_ground = False
                elif not game_active:
                    game_active, cactus_list, score, current_speed = True, [], 0, 8
                    dino_rect.midbottom = (100, 300)

    if game_active:
        velocity_y += gravity
        dino_rect.y += velocity_y
        if dino_rect.bottom >= 300:
            dino_rect.bottom, velocity_y, is_on_ground = 300, 0, True

        current_speed += 0.010
        score += 1
        if (score // 10) > high_score:
            high_score = score // 10
            save_high_score(high_score)

        spawn_timer += 1
        if spawn_timer > max(30, 70 - int(current_speed)):
            r = random.random()
            pos_x = 900
            if r < 0.7:
                cactus_list.append(cactus_img.get_rect(midbottom=(pos_x, 300)) if cactus_img else pygame.Rect(pos_x, 260, 30, 40))
            else:
                for i in range(2):
                    cactus_list.append(cactus_img.get_rect(midbottom=(pos_x + (i*40), 300)) if cactus_img else pygame.Rect(pos_x + (i*40), 260, 30, 40))
            spawn_timer = -random.randint(0, 30)

        for cactus in cactus_list:
            cactus.x -= current_speed
            if dino_rect.colliderect(cactus):
                game_active = False
                message_actuel = random.choice(messages_perdu) # ON CHOISIT LA PHRASE ICI

        cactus_list = [c for c in cactus_list if c.x > -100]

    # DESSIN
    if desert_bg: screen.blit(desert_bg, (0, 0))
    else: screen.fill((240, 230, 190))
    
    pygame.draw.line(screen, (100, 100, 100), (0, 300), (800, 300), 2)
    for cactus in cactus_list:
        if cactus_img: screen.blit(cactus_img, cactus)
        else: pygame.draw.rect(screen, (200, 50, 50), cactus)
    if dino_img: screen.blit(dino_img, dino_rect)
    else: pygame.draw.rect(screen, (83, 83, 83), dino_rect)

    screen.blit(font.render(f"SCORE: {score // 10}", True, (50, 50, 50)), (20, 20))
    screen.blit(font.render(f"HI: {high_score}", True, (130, 100, 50)), (700, 20))

    if not game_active:
        # Affichage du trash-talk centré
        msg_surf = font.render(message_actuel, True, (200, 50, 50))
        screen.blit(msg_surf, msg_surf.get_rect(center=(WIDTH//2, HEIGHT//2)))
        
        retry_surf = font.render("ESPACE pour rejouer", True, (80, 80, 80))
        screen.blit(retry_surf, retry_surf.get_rect(center=(WIDTH//2, HEIGHT//2 + 40)))

    pygame.display.flip()
    clock.tick(60)
