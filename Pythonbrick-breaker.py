import pygame
import random
import math

pygame.init()

# --- KONFIGURASI LAYAR ---
WIDTH, HEIGHT = 600, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Brick Breaker - Adjusted Height")

# --- WARNA NEON ---
BG_COLOR = (20, 20, 35)       
PADDLE_COLOR = (0, 255, 255)  
BALL_COLOR = (255, 255, 255)  

# Gradasi Warna Block (HP 1 s/d 5)
BLOCK_COLORS = {
    1: (255, 100, 50),   # Oranye (Paling Bawah - Empuk)
    2: (255, 200, 50),   # Kuning
    3: (50, 255, 100),   # Hijau
    4: (0, 150, 255),    # Biru
    5: (200, 50, 255)    # Ungu (Paling Atas - Keras)
}
GOLD = (255, 215, 0) 

# --- FONT ---
font = pygame.font.SysFont('arial', 16, bold=True)
large_font = pygame.font.SysFont('arial', 40, bold=True)

clock = pygame.time.Clock()
FPS = 60

# --- CLASS PARTIKEL ---
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 4)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 5)
        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed
        self.life = 20

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.life -= 1
        self.size -= 0.1

    def draw(self):
        if self.life > 0 and self.size > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.size))

# --- CLASS STRIKER (PADDLE) ---
class Striker:
    def __init__(self, width, height, speed):
        self.width = width
        self.height = height
        self.speed = speed
        self.posx = WIDTH // 2 - width // 2
        self.posy = HEIGHT - 50
        self.rect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def update(self, xFac):
        self.posx += self.speed * xFac
        if self.posx <= 0: self.posx = 0
        if self.posx + self.width >= WIDTH: self.posx = WIDTH - self.width
        self.rect.x = self.posx

    def draw(self):
        pygame.draw.rect(screen, PADDLE_COLOR, self.rect, border_radius=8)
        pygame.draw.rect(screen, (200, 255, 255), (self.posx + 5, self.posy + 3, self.width - 10, 3), border_radius=2)

# --- CLASS BLOCK ---
class Block:
    def __init__(self, x, y, size, hp, is_special=False):
        self.rect = pygame.Rect(x, y, size, size)
        self.hp = hp 
        self.is_special = is_special
        if is_special:
            self.hp = 1
            self.color = GOLD
        else:
            self.color = BLOCK_COLORS.get(hp, (255, 255, 255))
        
    def draw(self):
        if not self.is_special:
            self.color = BLOCK_COLORS.get(self.hp, (255, 255, 255))
        
        pygame.draw.rect(screen, self.color, self.rect, border_radius=3)
        pygame.draw.rect(screen, BG_COLOR, self.rect, 1, border_radius=3) 

# --- CLASS BALL ---
class Ball:
    def __init__(self, x, y, radius, speed):
        self.x = x
        self.y = y
        self.radius = radius
        self.base_speed = speed
        self.speed_x = random.choice([-3, 3])
        self.speed_y = -speed
        self.active = True
        self.rect = pygame.Rect(x-radius, y-radius, radius*2, radius*2)

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.rect.x = int(self.x - self.radius)
        self.rect.y = int(self.y - self.radius)

        if self.x <= self.radius or self.x >= WIDTH - self.radius:
            self.speed_x *= -1
        if self.y <= self.radius:
            self.speed_y *= -1
        
        if self.y >= HEIGHT:
            self.active = False

    def draw(self):
        if self.active:
            pygame.draw.circle(screen, BALL_COLOR, (int(self.x), int(self.y)), self.radius)

# --- FUNGSI GRID (DIMODIFIKASI) ---
def create_grid(rows, cols):
    blocks = []
    box_size = WIDTH // cols 
    
    # MODIFIKASI 1: Menaikkan posisi awal (Start Y)
    start_y = 40  # Sebelumnya 60, dinaikkan jadi 40 agar mepet atas

    for r in range(rows):
        # Gradasi Warna disesuaikan dengan 10 Baris
        if r < 2: hp = 5     # Ungu
        elif r < 4: hp = 4   # Biru
        elif r < 6: hp = 3   # Hijau
        elif r < 8: hp = 2   # Kuning
        else: hp = 1         # Oranye

        for c in range(cols):
            x = c * box_size
            y = start_y + r * box_size
            
            if random.random() < 0.08:
                blocks.append(Block(x, y, box_size, 1, is_special=True))
            else:
                blocks.append(Block(x, y, box_size, hp))
    return blocks

def show_message(main_text, sub_text):
    screen.fill(BG_COLOR)
    title = large_font.render(main_text, True, PADDLE_COLOR)
    sub = font.render(sub_text, True, (200, 200, 200))
    rect_t = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 20))
    rect_s = sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 30))
    screen.blit(title, rect_t)
    screen.blit(sub, rect_s)
    pygame.display.update()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False

# --- MAIN LOOP ---
def main():
    running = True
    
    striker = Striker(100, 15, 9) 
    balls = [Ball(WIDTH//2, HEIGHT-60, 5, 6)] 
    blocks = []
    particles = []
    
    score = 0
    lives = 3

    show_message("NEON BRICK BREAKER", "Press SPACE to Start")
    
    # MODIFIKASI 2: Mengurangi jumlah baris agar block tidak terlalu ke bawah
    # 10 Baris, 20 Kolom
    blocks = create_grid(10, 20) 

    while running:
        screen.fill(BG_COLOR)
        
        # Input
        striker_val = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: striker_val = -1
        if keys[pygame.K_RIGHT]: striker_val = 1
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Draw Blocks
        for block in blocks:
            block.draw()
            
        # Update Paddle
        striker.update(striker_val)
        striker.draw()

        # Update Particles
        for p in particles[:]:
            p.update()
            p.draw()
            if p.life <= 0:
                particles.remove(p)

        # Update Balls
        balls_active_count = 0
        for ball in balls[:]:
            if ball.active:
                balls_active_count += 1
                ball.update()
                ball.draw()
                
                if not ball.active: continue

                # Tabrakan Paddle
                if ball.rect.colliderect(striker.rect):
                    ball.speed_y *= -1
                    diff = ball.rect.centerx - striker.rect.centerx
                    ball.speed_x = diff / 8
                    
                # Tabrakan Block
                hit_index = ball.rect.collidelist([b.rect for b in blocks])
                if hit_index != -1:
                    hit_block = blocks[hit_index]
                    ball.speed_y *= -1
                    hit_block.hp -= 1
                    
                    if hit_block.hp <= 0:
                        for _ in range(6): 
                            particles.append(Particle(hit_block.rect.centerx, hit_block.rect.centery, hit_block.color))
                        
                        if hit_block.is_special:
                            score += 50
                            balls.append(Ball(ball.x, ball.y, 5, 5))
                            balls.append(Ball(ball.x, ball.y, 5, 5))
                        else:
                            score += 10
                            
                        blocks.pop(hit_index)

        # Level / Game Over Logic
        if not blocks:
            score += 200
            balls = [Ball(WIDTH//2, HEIGHT-60, 5, 7)]
            blocks = create_grid(10, 20) # Reset Grid dengan 10 baris juga
            
        if balls_active_count == 0:
            lives -= 1
            if lives > 0:
                balls = [Ball(WIDTH//2, HEIGHT-60, 5, 6)]
                striker.posx = WIDTH//2 - striker.width//2
            else:
                show_message("GAME OVER", f"Score: {score} | Press Space")
                score = 0
                lives = 3
                blocks = create_grid(10, 20)
                balls = [Ball(WIDTH//2, HEIGHT-60, 5, 6)]

        # UI
        score_surf = font.render(f"SCORE: {score}", True, PADDLE_COLOR)
        lives_surf = font.render(f"LIVES: {lives}", True, (255, 100, 100))
        screen.blit(score_surf, (20, 20))
        screen.blit(lives_surf, (WIDTH - 100, 20))

        pygame.display.update()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
    pygame.quit()