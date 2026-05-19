import pygame #pygame module 
import sys #system module 
import random #random module 

# ================= INIT =================
pygame.init()  #graphics
pygame.mixer.init() #sound

# ================= SCREEN =================
WIDTH, HEIGHT = 1000, 600 #screen size
screen = pygame.display.set_mode((WIDTH, HEIGHT)) #actual window 
pygame.display.set_caption("Bike Race Game") #title of the project

# ================= COLORS =================
WHITE = (255, 255, 255)
GRAY = (110, 110, 110)
DARK_GRAY = (70, 70, 70)
BLACK = (0, 0, 0)
GREEN = (40, 160, 40)
RED = (200, 0, 0)
YELLOW = (230, 230, 80)

# ================= FONTS =================
font = pygame.font.SysFont(None, 32)
big_font = pygame.font.SysFont(None, 64)
countdown_font = pygame.font.SysFont(None, 120)

# ================= ROAD =================
ROAD_WIDTH = 320
ROAD_X = (WIDTH - ROAD_WIDTH) // 2 #place the road in centre

# ================= SPEED =================
NORMAL_SPEED = 4 #bike moving speed
BOOST_MULTIPLIER = 1.5 #if you collect booster inc the speed by 1.5
SIDE_SPEED = 6 #move right or left 
player_speed = NORMAL_SPEED
forward_speed = player_speed

# ================= BIKE =================
bike_w, bike_h = 40, 60 #create bike 

# ================= LOAD IMAGE =================
def load_image(path, size): #adding imgs path-location, size-img size
    img = pygame.image.load(path).convert_alpha() #transparent img
    return pygame.transform.scale(img, size) #resize img

player_img = load_image("bike9.png", (bike_w, bike_h)) #player img
ai_img = load_image("car4.png", (bike_w, bike_h)) #enemy img
obstacle_img = load_image("rock4.png", (40, 40)) #obstacles img
booster_img = load_image("boost1.png", (35, 35)) #booseter img
tree_img = load_image("tree1.png", (70, 100)) #background tree img

# ================= SOUND =================
#crash sound
try:
    crash_sound = pygame.mixer.Sound("crash.mp3") #take audio from desktop
except:
    crash_sound = None #if the audio is not avaliable

#horn sound
try:
    horn_sound = pygame.mixer.Sound("horn.WAV") 
except:
    horn_sound = None


# ================= GAME VARIABLES =================
clock = pygame.time.Clock() #control FBS(frame per second)
distance = 0 #meter count
lives = 3 #player life count
game_over = False #game end status
race_started = False #after countdown game start
best_score = 0 

# ================= BOOST =================
BOOST_DURATION = 300  # 5 seconds at 60 FPS
booster_active = False  #boost on/off
booster_timer = 0

# ================= ROAD LINES =================
lines = [i / 12 for i in range(12)] #road lines

# ================= TREES =================
trees = []
for _ in range(10):
    trees.append({
        "x": random.choice([
            random.randint(0, ROAD_X - 80),#left side of the road
            random.randint(ROAD_X + ROAD_WIDTH + 20, WIDTH - 80) #right side of the road
        ]),
        "y": random.randint(-600, HEIGHT) #give natural spawn effect
    })

# ================= CLASSES =================
class Player:
    def __init__(self, x, y, img):
        self.x = x #horizontal position
        self.y = y #vertical position
        self.img = img #bike img
        self.rect = img.get_rect(topleft=(x, y)) #img border
    
    def move(self, dx):
        self.x += dx #add movement to player
        self.x = max(ROAD_X, min(self.x, ROAD_X + ROAD_WIDTH - bike_w)) #keep bike inside the road border
        self.rect.topleft = (self.x, self.y)
    
    def draw(self, screen):
        screen.blit(self.img, (self.x, self.y))

class AI_Bike:
    def __init__(self, x, y, img, speed):
        self.x = x 
        self.y = y 
        self.img = img 
        self.speed = speed #enemy car speed
        self.rect = img.get_rect(topleft=(x, y)) 
    
    def update(self, forward_speed):
        self.y += self.speed + forward_speed * 0.5 #moving downward 
        self.x = max(ROAD_X + 20, min(self.x, ROAD_X + ROAD_WIDTH - 60)) #within road
        self.rect.topleft = (self.x, self.y)
    
    def draw(self, screen):
        screen.blit(self.img, (self.x, self.y))

class Obstacle:
    def __init__(self, x, y, img, speed=0):
        self.x = x
        self.y = y
        self.img = img
        self.speed = speed #obstracle doesn't move
        self.rect = img.get_rect(topleft=(x, y))
    
    def update(self, forward_speed):
        self.y += forward_speed + self.speed #moving downward with player speed
        self.rect.topleft = (self.x, self.y)
    
    def draw(self, screen):
        screen.blit(self.img, (self.x, self.y))

# ================= FUNCTIONS =================
def draw_road():
    pygame.draw.rect(screen, DARK_GRAY, (ROAD_X - 6, 0, ROAD_WIDTH + 12, HEIGHT))#road border and road body
    pygame.draw.rect(screen, GRAY, (ROAD_X, 0, ROAD_WIDTH, HEIGHT))#road line
    lane_w = ROAD_WIDTH / 3 #center line
    for i in range(1, 3):
        x = ROAD_X + int(i * lane_w)
        for l in lines:
            pygame.draw.rect(screen, WHITE, (x, int(l * HEIGHT), 10, 30))

def reset_game():
    global distance, lives, game_over, race_started
    global player_speed, forward_speed, booster_active, booster_timer
    global player, ai_bikes, obstacles, booster

    distance = 0
    lives = 3
    game_over = False
    race_started = False
    player_speed = NORMAL_SPEED
    forward_speed = player_speed
    booster_active = False
    booster_timer = 0

    player = Player(WIDTH//2 - bike_w//2, HEIGHT - 120, player_img)

    ai_bikes = []
    for _ in range(3):
        ai_bikes.append(AI_Bike(
            random.randint(ROAD_X + 30, ROAD_X + ROAD_WIDTH - 70),
            random.randint(-600, -100),
            ai_img,
            random.randint(2, 4)
        ))

    obstacles = []
    for _ in range(5):
        obstacles.append(Obstacle(
            random.randint(ROAD_X + 5, ROAD_X + ROAD_WIDTH - 25),
            random.randint(-500, -50),
            obstacle_img
        ))

    booster = {
        "x": random.randint(ROAD_X + 20, ROAD_X + ROAD_WIDTH - 60),
        "y": -1200
    }

def countdown():
    global race_started
    for i in range(3, 0, -1):
        screen.fill(GREEN)
        draw_road()
        t = countdown_font.render(str(i), True, YELLOW)
        screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - t.get_height()//2))
        pygame.display.flip()
        pygame.time.delay(1000)
    race_started = True


# ================= START =================
reset_game()
countdown()

# ================= MAIN LOOP =================
while True: #infinite loop
    clock.tick(60) #control fbs
    screen.fill(GREEN)

    for event in pygame.event.get():
        if event.type == pygame.QUIT: #window close
            pygame.quit()
            sys.exit()
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h:
                if horn_sound:
                    horn_sound.play()



    # ================= GAME OVER SCREEN =================
    if game_over:
        best_score = max(best_score, distance)
        text = big_font.render("GAME OVER", True, RED)
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 100))
        screen.blit(font.render(f"Distance: {distance}", True, WHITE), (WIDTH//2 - 60, HEIGHT//2))
        screen.blit(font.render(f"Best Score: {best_score}", True, WHITE), (WIDTH//2 - 70, HEIGHT//2 + 40))
        msg = font.render("Press R to Restart | Q to Quit", True, WHITE)
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 80))
        pygame.display.flip()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:
            reset_game()
            countdown()
        if keys[pygame.K_q]:
            pygame.quit()
            sys.exit()
        continue

    # ================= INPUT =================
    keys = pygame.key.get_pressed()
    if race_started:
        if keys[pygame.K_LEFT]:
            player.move(-SIDE_SPEED)
        if keys[pygame.K_RIGHT]:
            player.move(SIDE_SPEED)

    # ================= DISTANCE & SPEED =================
    if race_started and not game_over:
        distance += forward_speed
        # Normal speed increases with every 1000m
        if not booster_active:  # only increase if not boosted
            player_speed = NORMAL_SPEED + distance // 2000
            forward_speed = player_speed

    player_rect = player.rect

    # ================= TREES =================
    for t in trees:
        t["y"] += forward_speed
        if t["y"] > HEIGHT:
            t["y"] = -120
        screen.blit(tree_img, (t["x"], t["y"]))

    # ================= ROAD =================
    draw_road()
    for i in range(len(lines)):
        lines[i] += forward_speed / HEIGHT
        if lines[i] > 1:
            lines[i] = 0

    # ================= BOOST =================
    if booster_active:
        booster_timer -= 1
        if booster_timer <= 0:
            booster_active = False
            forward_speed = player_speed  # return to normal speed after 5 sec

    booster["y"] += forward_speed
    if booster["y"] > HEIGHT:
        booster["x"] = random.randint(ROAD_X + 20, ROAD_X + ROAD_WIDTH - 60)
        booster["y"] = -100

    if player_rect.colliderect(pygame.Rect(booster["x"], booster["y"], 35, 35)):
        booster_active = True
        booster_timer = BOOST_DURATION
        forward_speed = player_speed * BOOST_MULTIPLIER
        booster["y"] = -2000

    screen.blit(booster_img, (booster["x"], booster["y"]))

    # ================= AI =================
    for ai in ai_bikes:
        ai.update(forward_speed)
        if player_rect.colliderect(ai.rect):
            lives -= 1
            if crash_sound:
                crash_sound.play()
            pygame.time.delay(300)
            ai.y = random.randint(-600, -100)
            if lives <= 0:
                game_over = True
        if ai.y > HEIGHT:
            ai.y = random.randint(-600, -100)
        ai.draw(screen)

    # ================= OBSTACLES =================
    for o in obstacles:
        o.update(forward_speed)
        if player_rect.colliderect(o.rect):
            lives -= 1
            if crash_sound:
                crash_sound.play()
            pygame.time.delay(300)
            o.y = random.randint(-500, -50)
            if lives <= 0:
                game_over = True
        if o.y > HEIGHT:
            o.y = random.randint(-600, -50)
        o.draw(screen)

    # ================= DIFFICULTY SCALING =================
    if distance % 1000 == 0 and len(obstacles) < 10:
        obstacles.append(Obstacle(
            random.randint(ROAD_X + 1, ROAD_X + ROAD_WIDTH - 5),
            random.randint(-800, -100),
            random.choice([obstacle_img, ai_img])
        ))

    # ================= PLAYER =================
    player.draw(screen)

    # ================= UI =================
    screen.blit(font.render(f"Distance: {distance}", True, BLACK), (10, 10))
    screen.blit(font.render(f"Lives: {lives}", True, RED), (10, 40))
    screen.blit(font.render(f"Speed: {forward_speed:.1f}", True, BLACK), (10, 70))  # speedometer

    pygame.display.flip()


