import random
import time
import warnings
from blessed import Terminal

__blessing__ = "4F6D2044756D204475726761796569204E616D616861"

# Mute blessed's unknown capability warnings for modern Linux terminals
warnings.filterwarnings("ignore", category=UserWarning, module="blessed")

# Game Settings
GRID_H = 20
GRID_W = 40


def get_high_score():
    try:
        with open("highscore.txt", "r") as f:
            return int(f.read())
    except (FileNotFoundError, ValueError):
        return 0  # If the file doesn't exist yet, your high score is 0


def save_high_score(score):
    with open("highscore.txt", "w") as f:
        f.write(str(score))


def main():
    term = Terminal()

    # 1998 State Variables
    current_level = 5

    # Create window and hide cursor
    # blessed uses a context manager instead of a wrapper function
    with term.fullscreen(), term.cbreak(), term.hidden_cursor():

        # ==========================================
        # THE MASTER ARCADE LOOP
        # ==========================================
        while True:

            # --- MAIN MENU UI ---
            selected_idx = 0
            menu_options = ["New Game", f"Level: {current_level}", "High Score", "Quit"]

            while True:  # Menu interaction loop
                menu_options[1] = f"Level: {current_level}"  # Update dynamic text
                frame = term.clear

                # Title
                title = " S N A K E "
                frame += term.move_xy(
                    (GRID_W // 2) - len(title) // 2 + 1, GRID_H // 4
                ) + term.green_reverse(title)

                # Draw Options
                for i, option in enumerate(menu_options):
                    y_pos = (GRID_H // 2) + i * 2
                    x_pos = (GRID_W // 2) - len(option) // 2 + 1

                    if i == selected_idx:
                        frame += term.move_xy(x_pos - 2, y_pos) + term.cyan(
                            "> " + option + " <"
                        )
                    else:
                        frame += term.move_xy(x_pos, y_pos) + term.cyan(option)

                # Instructions
                instructions = "ARROWS: Select/Change Level | ENTER: Confirm"
                frame += term.move_xy(
                    (GRID_W // 2) - len(instructions) // 2 + 1, GRID_H + 1
                ) + term.cyan(instructions)

                print(frame, end="", flush=True)

                # Menu Controls
                key = term.inkey()
                if key.is_sequence and key.name == "KEY_UP":
                    selected_idx = (selected_idx - 1) % len(menu_options)
                elif key.is_sequence and key.name == "KEY_DOWN":
                    selected_idx = (selected_idx + 1) % len(menu_options)
                # Change Level Math
                elif key.is_sequence and key.name == "KEY_LEFT" and selected_idx == 1:
                    if current_level > 1:
                        current_level -= 1
                elif key.is_sequence and key.name == "KEY_RIGHT" and selected_idx == 1:
                    if current_level < 9:
                        current_level += 1
                elif (key.is_sequence and key.name == "KEY_ENTER") or key in (
                    "\n",
                    "\r",
                ):
                    break  # User pressed Enter!

            # --- MENU ROUTING ---
            if selected_idx == 1:
                # Level change is handled in the UI loop, so just loop back
                continue
            elif selected_idx == 2:
                # Show High Score Screen
                hs = get_high_score()
                frame = term.clear
                title = " HIGH SCORE "
                hs_msg = f" {hs} "

                frame += term.move_xy(
                    (GRID_W // 2) - len(title) // 2 + 1, GRID_H // 2 - 1
                ) + term.green_reverse(title)
                frame += term.move_xy(
                    (GRID_W // 2) - len(hs_msg) // 2 + 1, GRID_H // 2 + 1
                ) + term.cyan(hs_msg)

                return_msg = " PRESS ANY KEY TO RETURN "
                frame += term.move_xy(
                    (GRID_W // 2) - len(return_msg) // 2 + 1, GRID_H + 1
                ) + term.cyan(return_msg)

                print(frame, end="", flush=True)
                term.inkey()  # Wait for them to press a key
                continue  # Go back to the main menu
            elif selected_idx == 3:
                # Quit the game gracefully
                return

            # ==========================================
            # GAMEPLAY INITIALIZATION
            # ==========================================
            # 1998 Speed Math: Level 1 is 0.25s, Level 9 is 0.05s
            tick_rate = 0.275 - (current_level * 0.025)
            score = 0
            snake = [
                (GRID_H // 2, GRID_W // 2),
                (GRID_H // 2, GRID_W // 2 - 1),
                (GRID_H // 2, GRID_W // 2 - 2),
            ]
            direction = (0, 1)
            input_queue = []  # The 1998 memory buffer

            # Spawn food
            def spawn_food():
                all_spaces = {
                    (y, x) for y in range(1, GRID_H + 1) for x in range(1, GRID_W + 1)
                }
                snake_spaces = set(snake)
                empty_spaces = list(all_spaces - snake_spaces)
                if empty_spaces:
                    return random.choice(empty_spaces)
                return None

            food = spawn_food()

            # Start Screen
            print(term.clear, end="")
            start_msg = " PRESS ANY KEY TO START "
            # NOTE: blessed uses (x, y) for drawing, NOT (y, x) like curses!
            print(
                term.move_xy((GRID_W // 2) - len(start_msg) // 2 + 1, GRID_H // 2)
                + term.cyan(start_msg),
                end="",
                flush=True,
            )
            term.inkey()

            # --- ACTIVE GAME LOOP ---
            game_over = False
            last_move_time = time.time()  # Track the exact system clock

            while not game_over:
                # Read input super fast (0.01s) so the engine doesn't stutter
                key = term.inkey(timeout=0.01)

                # --- THE PAUSE BUTTON ---
                # Check if it's a standard key (not an arrow) and if it's 'p' or 'P'
                if key and not key.is_sequence and key.lower() == "p":
                    pause_msg = " PAUSED "
                    # Draw a cool yellow highlighted PAUSED box in the dead center
                    print(
                        term.move_xy(
                            (GRID_W // 2) - len(pause_msg) // 2 + 1, GRID_H // 2
                        )
                        + term.yellow_reverse(pause_msg),
                        end="",
                        flush=True,
                    )

                    # Trap the game in an infinite loop that ignores everything except 'P'
                    while True:
                        unpause_key = term.inkey()
                        if (
                            unpause_key
                            and not unpause_key.is_sequence
                            and unpause_key.lower() == "p"
                        ):
                            last_move_time = (
                                time.time()
                            )  # Reset the clock so the snake doesn't warp after unpausing
                            break  # Break out of the trap!

                    continue  # Skip the rest of this frame so the snake doesn't take a blind step

                # blessed checks arrow keys via key.is_sequence and key.name
                if key and key.is_sequence:
                    if len(input_queue) < 2:
                        input_queue.append(key.name)

                # --- THE DELTA CLOCK ---
                # Only move and draw IF the exact tick_rate has actually passed
                if time.time() - last_move_time >= tick_rate:
                    last_move_time = time.time()  # Reset the timer

                    # Process exactly one buffered input per frame
                    if input_queue:
                        k = input_queue.pop(0)
                        if k == "KEY_UP" and direction != (1, 0):
                            direction = (-1, 0)
                        elif k == "KEY_DOWN" and direction != (-1, 0):
                            direction = (1, 0)
                        elif k == "KEY_LEFT" and direction != (0, 1):
                            direction = (0, -1)
                        elif k == "KEY_RIGHT" and direction != (0, -1):
                            direction = (0, 1)

                    # Move snake
                    head_y, head_x = snake[0]
                    new_head = (head_y + direction[0], head_x + direction[1])
                    snake.insert(0, new_head)

                    # Check food (and check for a Perfect Game!)
                    if food and new_head == food:
                        # 1998 Scoring Math!
                        score += current_level * 10
                        food = spawn_food()
                        if not food:
                            # You literally filled the board. You win.
                            game_over = True
                            break
                    else:
                        snake.pop()

                    # Collision: wall and self
                    if (
                        new_head[0] <= 0
                        or new_head[0] >= GRID_H + 1
                        or new_head[1] <= 0
                        or new_head[1] >= GRID_W + 1
                        or new_head in snake[1:]
                    ):
                        game_over = True
                        break

                    # --- DRAWING THE FRAME ---
                    frame = term.clear

                    # 1. Border (blessed doesn't have a built-in border, so we draw a clean box)
                    for x in range(GRID_W + 2):
                        frame += term.move_xy(x, 0) + term.cyan("═")
                        frame += term.move_xy(x, GRID_H + 1) + term.cyan("═")
                    for y in range(GRID_H + 2):
                        frame += term.move_xy(0, y) + term.cyan("║")
                        frame += term.move_xy(GRID_W + 1, y) + term.cyan("║")

                    frame += term.move_xy(0, 0) + term.cyan("╔")
                    frame += term.move_xy(GRID_W + 1, 0) + term.cyan("╗")
                    frame += term.move_xy(0, GRID_H + 1) + term.cyan("╚")
                    frame += term.move_xy(GRID_W + 1, GRID_H + 1) + term.cyan("╝")

                    # 2. Food
                    # The 1998 Solid Block graphics
                    if food:
                        fy, fx = food
                        frame += term.move_xy(fx, fy) + term.red("■")

                    # 3. Snake
                    # The 1998 Solid Block graphics
                    for y, x in snake:
                        frame += term.move_xy(x, y) + term.green("■")

                    # Print the entire frame at once
                    print(frame, end="", flush=True)

            # ==========================================
            # GAME OVER SCREEN
            # ==========================================
            current_hs = get_high_score()
            new_hs_msg = ""

            # Did we beat the record?
            if score > current_hs:
                save_high_score(score)
                new_hs_msg = " NEW HIGH SCORE! "

            frame = term.clear
            msg = " GAME OVER "
            score_msg = f" SCORE: {score} "

            frame += term.move_xy(
                (GRID_W // 2) - len(msg) // 2 + 1, GRID_H // 2 - 1
            ) + term.red_reverse(msg)
            frame += term.move_xy(
                (GRID_W // 2) - len(score_msg) // 2 + 1, GRID_H // 2 + 1
            ) + term.cyan(score_msg)

            # If they broke the record, show them!
            if new_hs_msg:
                frame += term.move_xy(
                    (GRID_W // 2) - len(new_hs_msg) // 2 + 1, GRID_H // 2 + 3
                ) + term.green_reverse(new_hs_msg)

            print(frame, end="", flush=True)
            time.sleep(2.5)
            # The while True loop automatically kicks you back up to the Main Menu now!


if __name__ == "__main__":
    main()
