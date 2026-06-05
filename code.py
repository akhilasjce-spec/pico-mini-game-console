import board
import busio
import digitalio
import time
import random
from pico_i2c_lcd import I2cLcd

# ---------------- LCD ----------------
i2c = busio.I2C(board.GP1, board.GP0)
lcd = I2cLcd(i2c, 0x27, 2, 16)

# ---------------- Buttons ----------------
btn_up = digitalio.DigitalInOut(board.GP2)
btn_up.direction = digitalio.Direction.INPUT
btn_up.pull = digitalio.Pull.UP

btn_down = digitalio.DigitalInOut(board.GP3)
btn_down.direction = digitalio.Direction.INPUT
btn_down.pull = digitalio.Pull.UP

btn_select = digitalio.DigitalInOut(board.GP4)
btn_select.direction = digitalio.Direction.INPUT
btn_select.pull = digitalio.Pull.UP

btn_back = digitalio.DigitalInOut(board.GP5)
btn_back.direction = digitalio.Direction.INPUT
btn_back.pull = digitalio.Pull.UP

menu = [
    "Flappy Bird",
    "Dodge Car",
    "Reaction",
    "Catch Block"
]

selected = 0


# ---------------- FLAPPY ----------------
def wait_to_start(title, line1, line2):

    lcd.clear()

    lcd.move_to(0, 0)
    lcd.putstr(title[:16])

    time.sleep(1.5)

    lcd.clear()

    lcd.move_to(0, 0)
    lcd.putstr(line1[:16])

    lcd.move_to(0, 1)
    lcd.putstr(line2[:16])

    time.sleep(2)

    lcd.clear()
    lcd.move_to(0, 0)
    lcd.putstr("PRESS 3")

    lcd.move_to(0, 1)
    lcd.putstr("TO START")

    while btn_select.value:
        time.sleep(0.1)

    while not btn_select.value:
        pass

    lcd.clear()
    
def flappy():
    wait_to_start(
        "FLAPPY BIRD",
        "3=JUMP",
        "4=EXIT"
    )
    bird_row = 0
    pipe_x = 15
    gap = random.randint(0, 1)
    score = 0

    lcd.clear()

    while True:

        if not btn_back.value:
            return

        # jump
        if not btn_select.value:
            bird_row = 0
        else:
            bird_row = 1

        row0 = [" "] * 16
        row1 = [" "] * 16

        # bird
        if bird_row == 0:
            row0[1] = "A"
        else:
            row1[1] = "A"

        # pipe
        if 0 <= pipe_x < 16:
            if gap == 0:
                row1[pipe_x] = "|"
            else:
                row0[pipe_x] = "|"

        score_text = str(score)

        for i, c in enumerate(score_text):
            if 13 + i < 16:
                row0[13 + i] = c

        lcd.move_to(0, 0)
        lcd.putstr("".join(row0))

        lcd.move_to(0, 1)
        lcd.putstr("".join(row1))

        # collision
        if pipe_x == 1:
            if bird_row != gap:

                lcd.clear()
                lcd.move_to(3, 0)
                lcd.putstr("GAME OVER")

                lcd.move_to(2, 1)
                lcd.putstr("Score:")
                lcd.putstr(str(score))

                while btn_back.value:
                    time.sleep(0.1)

                return

        pipe_x -= 1

        if pipe_x < 0:
            pipe_x = 15
            gap = random.randint(0, 1)
            score += 1

        time.sleep(0.12)

# ---------------- REACTION GAME ----------------
def reaction():
    wait_to_start(
    "REACTION",
    "3=PRESS",
    "WHEN READY")
    score = 0

    while True:

        lcd.clear()
        lcd.move_to(5, 0)
        lcd.putstr("WAIT")

        # random wait
        wait_time = random.uniform(1, 4)
        time.sleep(wait_time)

        lcd.clear()
        lcd.move_to(2, 0)
        lcd.putstr("PRESS NOW!")

        start = time.monotonic()

        pressed = False

        while True:

            if not btn_back.value:
                return

            if not btn_select.value:
                pressed = True
                break

        reaction_time = time.monotonic() - start

        lcd.clear()
        lcd.move_to(0, 0)
        lcd.putstr("Time:")

        lcd.putstr(str(round(reaction_time, 2)))

        # scoring
        if reaction_time < 0.30:
            score += 5
        elif reaction_time < 0.60:
            score += 3
        else:
            score += 1

        lcd.move_to(0, 1)
        lcd.putstr("Score:")
        lcd.putstr(str(score))

        time.sleep(2)


# ---------------- CATCH BLOCK ----------------
def catch_block():
    wait_to_start(
    "CATCH BLOCK",
    "1=LEFT",
    "2=RIGHT")
    player_x = 7
    block_x = random.randint(0, 15)
    block_row = 0
    score = 0

    lcd.clear()

    while True:

        if not btn_back.value:
            return

        # move player
        if not btn_up.value:
            player_x -= 1

        if not btn_down.value:
            player_x += 1

        # limits
        if player_x < 0:
            player_x = 0

        if player_x > 15:
            player_x = 15

        row0 = [" "] * 16
        row1 = [" "] * 16

        # falling block
        if block_row == 0:
            row0[block_x] = "O"
        else:
            row1[block_x] = "O"

        # player basket
        row1[player_x] = "A"

        # score
        score_text = str(score)

        for i, c in enumerate(score_text):
            if 12 + i < 16:
                row0[12 + i] = c

        lcd.move_to(0, 0)
        lcd.putstr("".join(row0))

        lcd.move_to(0, 1)
        lcd.putstr("".join(row1))

        time.sleep(0.2)

        block_row += 1

        # catch or miss
        if block_row > 1:

            if player_x == block_x:
                score += 1
            else:
                lcd.clear()

                lcd.move_to(3, 0)
                lcd.putstr("GAME OVER")

                lcd.move_to(2, 1)
                lcd.putstr("Score:")
                lcd.putstr(str(score))

                while btn_back.value:
                    time.sleep(0.1)

                return

            block_row = 0
            block_x = random.randint(0, 15)


# ---------------- DODGE CAR ----------------
def dodge():
    wait_to_start(
    "DODGE CAR",
    "1=UP",
    "2=DOWN")
    player_row = 0
    enemy_x = 15
    enemy_row = random.randint(0, 1)
    score = 0

    lcd.clear()

    while True:

        if not btn_back.value:
            return

        if not btn_up.value:
            player_row = 0

        if not btn_down.value:
            player_row = 1

        row0 = [" "] * 16
        row1 = [" "] * 16

        # player
        if player_row == 0:
            row0[1] = "A"
        else:
            row1[1] = "A"

        # enemy
        if 0 <= enemy_x < 16:
            if enemy_row == 0:
                row0[enemy_x] = "X"
            else:
                row1[enemy_x] = "X"

        score_text = str(score)

        for i, c in enumerate(score_text):
            if 13 + i < 16:
                row0[13 + i] = c

        lcd.move_to(0, 0)
        lcd.putstr("".join(row0))

        lcd.move_to(0, 1)
        lcd.putstr("".join(row1))

        # collision
        if enemy_x == 1 and enemy_row == player_row:

            lcd.clear()

            lcd.move_to(3, 0)
            lcd.putstr("GAME OVER")

            lcd.move_to(2, 1)
            lcd.putstr("Score:")
            lcd.putstr(str(score))

            while btn_back.value:
                time.sleep(0.1)

            return

        enemy_x -= 1

        if enemy_x < 0:
            enemy_x = 15
            enemy_row = random.randint(0, 1)
            score += 1

        time.sleep(0.10)


# ---------------- MENU ----------------
while True:

    lcd.clear()
    lcd.move_to(0, 0)
    lcd.putstr("1 FLAPPY 2 DODGE")

    lcd.move_to(0, 1)
    lcd.putstr("3 REACTION 4 CATCH")

    # GP2 -> Flappy
    if not btn_up.value:
        while not btn_up.value:
            pass
        flappy()

    # GP3 -> Dodge
    elif not btn_down.value:
        while not btn_down.value:
            pass
        dodge()

    # GP4 -> Reaction
    elif not btn_select.value:
        while not btn_select.value:
            pass
        reaction()

    # GP5 -> Catch
    elif not btn_back.value:
        while not btn_back.value:
            pass
        catch_block()

    time.sleep(0.1)
    
