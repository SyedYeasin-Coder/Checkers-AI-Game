
# Checkers AI Game

This is a Python Checkers game with an AI opponent using the minimax algorithm, built with the [pygame](https://www.pygame.org/) framework.

## 🚀 Installation & Setup

Follow these steps to download, install, and run the game on your computer:

### 1. Clone the Repository

Open a terminal (Command Prompt, PowerShell, or Terminal) and run:

```
git clone https://github.com/SyedYeasin-Coder/Checkers-AI-Game.git
cd Checkers-AI-Game
```

### 2. Install Python

Make sure you have [Python 3.7+](https://www.python.org/downloads/) installed. You can check your version with:

```
python --version
```

### 3. Create a Virtual Environment (Recommended)

It's best to use a virtual environment to avoid conflicts with other Python packages:

```
python -m venv venv
venv\Scripts\activate   # On Windows
# OR
source venv/bin/activate # On macOS/Linux
```

### 4. Install Dependencies

Install the required packages (mainly pygame):

```
pip install -r requirements.txt
```

### 5. Run the Game

Start the game with:

```
python main.py
```

The game window should open. Enjoy playing Checkers against the AI!

---

## ❓ Troubleshooting

- If you get a `ModuleNotFoundError` for `pygame`, make sure you installed the requirements in the correct environment.
- If the game window does not appear, check that your Python and pygame installation are working by running:
	```
	python -m pygame.examples.aliens
	```

## 📦 Requirements

- Python 3.7 or higher
- pygame (see requirements.txt)

## 📄 License

This project is licensed under the Custom License – see the [LICENSE](LICENSE) file for details.
