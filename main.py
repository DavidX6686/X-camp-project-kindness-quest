import turtle
import random

# --- Screen Setup ---
wn = turtle.Screen()
wn.title("Kindness Quest")
wn.bgcolor("lightblue")
wn.setup(width=800, height=600)
wn.tracer(0)

# --- Player ---
player = turtle.Turtle()
player.shape("square")
player.color("black")
player.shapesize(stretch_wid=1, stretch_len=1)  # 20x20 px
player.penup()
player.goto(-300, -100)  # start a bit above ground

player_dx = 0
player_dy = 0
on_ground = True

# --- Terrain + NPCs ---
platforms = []
npcs = []
current_level = 0
in_minigame = False

# --- Minigame Globals ---
basket = None
apples = []
caught = 0
balloon = None
balloon_time = 0

TILE_SIZE = 40   # block size

# --- Level data ---
levels = [
    [
        "................................",
        "................................",
        "................................",
        "..............XX................",
        "........N.....XX......N.........",
        "....XXX....................XXX..",
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    ],
    [
        "................................",
        "................................",
        "..............XXX...............",
        "............XX...XX.............",
        "........N..................N....",
        "......XXXX..........XX..........",
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    ],
    [
        "................................",
        "...................XX...........",
        ".............N.....XX.....N.....",
        "...........XXXX.................",
        ".....XXX...................XXX..",
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    ]
]

# --- Build a level from grid ---
def load_level(level_index):
    global platforms, npcs, current_level
    clear_level()
    grid = levels[level_index]

    # Bottom row sits at screen bottom
    bottom_y = -280
    grid_height = len(grid)
    start_y = bottom_y + (grid_height - 1) * TILE_SIZE

    for row, line in enumerate(grid):
        for col, char in enumerate(line):
            x = -380 + col * TILE_SIZE
            y = start_y - row * TILE_SIZE

            if char == "X":  # ground block
                plat = turtle.Turtle()
                plat.shape("square")
                plat.penup()
                plat.shapesize(stretch_wid=2, stretch_len=2)  # 40x40

                # Grass on top, dirt below
                if row == 0 or grid[row-1][col] != "X":
                    plat.color("forest green")
                else:
                    plat.color("saddle brown")
                plat.goto(x, y)
                platforms.append(plat)

            elif char == "N":  # NPC
                npc_turtle = turtle.Turtle()
                npc_turtle.shape("turtle")
                npc_turtle.color("orange")
                npc_turtle.penup()
                npc_turtle.goto(x, y + 20)
                npcs.append({"turtle": npc_turtle, "helped": False, "minigame": None})

    current_level = level_index

def clear_level():
    global platforms, npcs
    for plat in platforms:
        plat.hideturtle()
    for npc in npcs:
        npc["turtle"].hideturtle()
    platforms = []
    npcs = []

# --- Controls ---
def go_left():
    global player_dx
    player_dx = -4

def go_right():
    global player_dx
    player_dx = 4

def stop():
    global player_dx
    player_dx = 0

def jump():
    global player_dy, on_ground
    if on_ground:
        player_dy = 12
        on_ground = False

def try_minigame():
    global in_minigame
    if in_minigame:
        return
    for npc in npcs:
        if not npc["helped"] and player.distance(npc["turtle"]) < 30:
            npc["turtle"].hideturtle()
            start_minigame(npc)

# --- Minigames ---
def start_minigame(npc):
    global in_minigame, basket, apples, caught, balloon, balloon_time
    in_minigame = True

    # First NPC: apple catching
    if current_level == 0:
        basket = turtle.Turtle()
        basket.shape("square")
        basket.color("brown")
        basket.shapesize(stretch_wid=1, stretch_len=2)
        basket.penup()
        apples = []
        caught = 0

        def drop_apple():
            global apples
            if not in_minigame:
                return
            apple = turtle.Turtle()
            apple.shape("circle")
            apple.color("red")
            apple.penup()
            apple.goto(random.randint(-300, 300), 250)
            apples.append(apple)
            wn.ontimer(drop_apple, 1000)

        drop_apple()

    # Second NPC: balloon chase
    elif current_level == 1:
        balloon = turtle.Turtle()
        balloon.shape("circle")
        balloon.color("pink")
        balloon.penup()
        balloon.goto(-200, 100)
        balloon_time = 0

def end_minigame(npc):
    global in_minigame, apples, basket, balloon
    in_minigame = False
    npc["helped"] = True
    npc["turtle"].color("gray")
    npc["turtle"].showturtle()

    # Clear apples/basket
    if basket:
        basket.hideturtle()
        basket = None
    for apple in apples:
        apple.hideturtle()
    apples = []

    # Clear balloon
    if balloon:
        balloon.hideturtle()
        balloon = None

# --- Level changing ---
def next_level():
    global current_level
    if current_level + 1 < len(levels):
        load_level(current_level + 1)
        player.goto(-360, -100)
    else:
        win_message = turtle.Turtle()
        win_message.hideturtle()
        win_message.penup()
        win_message.goto(0, 0)
        win_message.write("You reached the final area!",
                          align="center", font=("Arial", 20, "bold"))

def prev_level():
    global current_level
    if current_level > 0:
        load_level(current_level - 1)
        player.goto(360, -100)

# --- Game Update Loop with collisions ---
def update():
    global player_dx, player_dy, on_ground, caught, balloon_time

    # Hitbox sizes
    PLAYER_HALF = 10   # player 20x20
    BLOCK_HALF = 20    # block 40x40
    EPS = 1.0

    # --- Horizontal movement ---
    new_x = player.xcor() + player_dx
    new_y = player.ycor()

    for plat in platforms:
        px1, px2 = new_x - PLAYER_HALF, new_x + PLAYER_HALF
        py1, py2 = new_y - PLAYER_HALF, new_y + PLAYER_HALF
        bx1, bx2 = plat.xcor() - BLOCK_HALF, plat.xcor() + BLOCK_HALF
        by1, by2 = plat.ycor() - BLOCK_HALF, plat.ycor() + BLOCK_HALF

        if px2 > bx1 and px1 < bx2 and py2 > by1 and py1 < by2:
            if player_dx > 0:
                new_x = bx1 - PLAYER_HALF
            elif player_dx < 0:
                new_x = bx2 + PLAYER_HALF
            player_dx = 0

    player.setx(new_x)

    # --- Gravity ---
    player_dy -= 0.5
    new_y = player.ycor() + player_dy
    on_ground = False

    # --- Vertical collisions ---
    for plat in platforms:
        px1, px2 = player.xcor() - PLAYER_HALF, player.xcor() + PLAYER_HALF
        py1, py2 = new_y - PLAYER_HALF, new_y + PLAYER_HALF
        bx1, bx2 = plat.xcor() - BLOCK_HALF, plat.xcor() + BLOCK_HALF
        by1, by2 = plat.ycor() - BLOCK_HALF, plat.ycor() + BLOCK_HALF

        if px2 > bx1 and px1 < bx2 and py2 > by1 and py1 < by2:
            if player_dy <= 0:
                new_y = by2 + PLAYER_HALF
                player_dy = 0
                on_ground = True
            else:
                new_y = by1 - PLAYER_HALF
                player_dy = 0

    player.sety(new_y)

    # --- Edge check (don’t hover) ---
    if on_ground:
        player_bottom = player.ycor() - PLAYER_HALF
        supported = False
        for plat in platforms:
            bx1, bx2 = plat.xcor() - BLOCK_HALF, plat.xcor() + BLOCK_HALF
            top = plat.ycor() + BLOCK_HALF
            if bx1 < player.xcor() < bx2 and abs(player_bottom - top) <= EPS:
                supported = True
                break
        if not supported:
            on_ground = False
            if player_dy >= 0:
                player_dy = -1

    # --- Level transitions ---
    if player.xcor() > 380:
        next_level()
    if player.xcor() < -380:
        prev_level()

    # --- Minigames ---
    if in_minigame:
        # Apple catching
        if basket:
            basket.goto(player.xcor(), player.ycor() + 25)
            for apple in apples[:]:
                apple.sety(apple.ycor() - 5)
                if apple.ycor() < -280:
                    apple.hideturtle()
                    apples.remove(apple)
                elif apple.distance(basket) < 20:
                    caught += 1
                    apple.hideturtle()
                    apples.remove(apple)
            if caught >= 10:
                for npc in npcs:
                    if not npc["helped"]:
                        end_minigame(npc)

        # Balloon chase
        if balloon:
            balloon.setx(balloon.xcor() + 3)
            balloon_time += 1
            if balloon_time > 200:  # ~10 seconds
                for npc in npcs:
                    if not npc["helped"]:
                        end_minigame(npc)

    wn.update()
    wn.ontimer(update, 20)

# --- Bind keys ---
wn.listen()
wn.onkeypress(go_left, "Left")
wn.onkeypress(go_left, "a")
wn.onkeypress(go_right, "Right")
wn.onkeypress(go_right, "d")
wn.onkeyrelease(stop, "Left")
wn.onkeyrelease(stop, "Right")
wn.onkeyrelease(stop, "a")
wn.onkeyrelease(stop, "d")
wn.onkeypress(jump, "space")
wn.onkeypress(jump, "Up")
wn.onkeypress(jump, "w")
wn.onkeypress(try_minigame, "e")

# --- Start ---
load_level(0)
update()
wn.mainloop()
