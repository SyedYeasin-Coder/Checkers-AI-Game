# Checkers AI Game

A desktop Checkers game built in Python with `pygame`. Play as the red pieces against a white-piece AI powered by a Minimax search with alpha-beta pruning.

## Features

- Human vs. AI checkers gameplay
- 8x8 board with 12 pieces per side
- Mandatory captures and multi-capture moves
- Kings that can move in both directions
- Automatic turn switching and AI response delay
- Capture, move, menu, and win/loss sound effects
- Interactive Options menu
- Adjustable board square size, window width, and volume
- Resizable, movable native Windows window frame
- Automatic window positioning inside the available taskbar area
- AI Minimax and alpha-beta decision debug view
- Pause menu with resume, restart, options, and exit actions

## Screenshots

### Main Menu

![Checkers AI main menu](screenshots/main-menu.png)

### Gameplay

![Checkers AI gameplay](screenshots/gameplay.png)

The screenshots show the main menu and a normal game board with the score panel.

## Installation and Setup

### Requirements

- Windows, macOS, or Linux
- Python 3.7 or higher
- `pygame`
- An audio device is optional; the game starts normally if audio initialization fails

### 1. Clone the Repository

Open Command Prompt, PowerShell, macOS Terminal, or Linux Terminal:

```bash
git clone https://github.com/SyedYeasin-Coder/Checkers-AI-Game.git
cd Checkers-AI-Game
```

### 2. Create a Virtual Environment

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The game currently requires `pygame`.

### 4. Run the Game

Windows:

```powershell
python main.py
```

macOS/Linux:

```bash
python3 main.py
```

## How to Play

1. Start the game from **START GAME**.
2. The human player controls the **red** pieces.
3. The AI controls the **white** pieces.
4. Red moves first.
5. Click a red piece to select it.
6. Valid destinations are marked with blue circles.
7. Click a blue destination to move.
8. When a move captures one or more pieces, the pieces are removed after the move.
9. The turn changes to the AI after the human's move.
10. Multi-capture moves are available through the game's valid-move logic.
11. A piece becomes a king when it reaches the opposite end of the board.
12. Kings show a crown and can move in both forward and backward directions.

### Winning and Game End

A player wins by removing every opposing piece or leaving the opponent without any valid moves.

If neither side has enough pieces or both sides have the same piece count when no valid moves remain, the result is a draw.

<<<<<<< HEAD
This project is licensed under the Custom License – see the [LICENSE](LICENSE) file for details.
=======
When the game ends:

- **ENTER** returns to the main menu.
- The top score panel continues to show red and white captured-piece counts.

## Main Menu

- **START GAME**: Start a match.
- **OPTIONS**: Open board, window, and audio settings.
- **EXIT**: Close the application.

## Options

Open **OPTIONS** from the main menu or pause menu.

| Option | Available Values | What It Changes |
|---|---|---|
| Board square size | 70, 80, 90, 100, 110, or 120 pixels | Board cell size |
| Window width | 800, 900, or 1000 pixels | Initial or preset game window width |
| Volume | 0% to 100%, in 10% steps | Menu and game sound volume |

Each setting has a **-** and **+** button. Use **APPLY SETTINGS** to save the selected values to the current session, **BACK** to leave without applying, or **EXIT** to close the game.

Board and window dimensions are limited automatically so the window remains within the laptop taskbar/work area. The window is centered when created and can be dragged by its native title bar.

## Window Controls

- Drag the title bar to move the window.
- Drag the native window borders or corners to resize it.
- The window uses the Windows work area instead of covering the taskbar.
- A small laptop screen automatically receives a smaller board size.

## Pause Menu

Press **ESC** during a game to open the pause menu.

- **RESUME**: Continue the game.
- **RESTART**: Begin a new match.
- **OPTIONS**: Open the settings menu.
- **EXIT**: Leave the match and return to the main menu flow.

## Keyboard Controls

| Key | Action |
|---|---|
| **ESC** | Pause or resume the game |
| **ENTER** | Return to the menu after game over |
| **D** | Toggle the AI debug overlay |
| **P** | Pause or resume AI debug processing |
| **[** | Slow the AI debug step delay |
| **]** | Speed up the AI debug step delay |

## AI Thinking Debug View

During the AI's turn, press **D** to display the Minimax alpha-beta debug view. The overlay shows:

- Current board position
- Current and intended AI moves
- Current search depth
- Alpha and beta values
- Current and best evaluations
- Number of visited nodes
- Number of alpha-beta pruned branches
- A decision tree with MAX and MIN nodes
- The active debug step delay

Press **P** to pause or resume the overlay. Use **[** and **]** to change the delay from 0 to 1000 milliseconds.

Blue debug-tree nodes represent MAX nodes. Red nodes represent MIN nodes. Pruned branches are shown with dashed lines and an `X`.

## Troubleshooting

### `pygame` Is Not Found

Activate the virtual environment, then reinstall dependencies:

```bash
python -m pip install -r requirements.txt
```

### The Game Window Is Too Large

Open **OPTIONS** and choose a smaller board square size or window width, then select **APPLY SETTINGS**. The window also adjusts automatically to the detected screen work area.

### No Sound

The game continues if pygame audio initialization fails. Check the system volume and audio device, then lower or raise the volume in **OPTIONS**.

### Test pygame

If pygame does not initialize correctly, run:

```bash
python -m pygame.examples.aliens
```

## Project Structure

```text
main.py                 Main menus, window setup, controls, and game loop
checkers/               Board, piece, game, and color constants
minimax/                Minimax and alpha-beta implementation
sounds/                 Sound loading and playback
assets/                 Crown and other visual assets
screenshots/            README screenshots
requirements.txt        Python dependencies
```

## License

This project is protected by a **Custom All Rights Reserved License**. No person or organization may copy, use, modify, reproduce, distribute, publish, sublicense, integrate, or create derivative works from this project for personal, academic, educational, research, or commercial purposes without prior written permission from the copyright holder.

Viewing or running the project does not grant a license to reuse or redistribute its source code or assets. See [LICENSE](LICENSE) for the complete terms.
>>>>>>> cb08e13 (Updated main.py and added license and proper readme)
