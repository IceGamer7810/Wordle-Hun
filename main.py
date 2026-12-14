import tkinter as tk
import random

from validate import validate
from words import get_words


# ==========================================
# Configuration
# ==========================================

LANGUAGE_CODE = "en"

LANGUAGE = {
    "hu": {
        "title": "Wordle",
        "new_word": "Új szó",
        "win": "Gratulálok! Eltaláltad!",
        "lose": "Sajnos nem sikerült!",
        "invalid_word": "Érvénytelen szó!",
        "placeholder": "Írj be egy szót!",
        "attempts": "Próbálkozások"
    },

    "en": {
        "title": "Wordle",
        "new_word": "New word",
        "win": "Congratulations! You got it!",
        "lose": "Better luck next time!",
        "invalid_word": "Invalid word!",
        "placeholder": "Enter a word!",
        "attempts": "Attempts"
    }
}


TEXT = LANGUAGE[LANGUAGE_CODE]


# ==========================================
# Constants
# ==========================================

WORD_LENGTH = 5
MAX_ATTEMPTS = 6

COLORS = {
    "background": "#121213",
    "tile_empty": "#121213",
    "tile_filled": "#121213",
    "tile_border": "#3a3a3c",
    "correct": "#538d4e",
    "present": "#b59f3b",
    "absent": "#3a3a3c",
    "text": "#ffffff",
    "button": "#538d4e"
}

FONT = ("Arial", 22, "bold")


# ==========================================
# Game
# ==========================================

class Wordle:

    def __init__(self, root):

        self.root = root
        self.root.title(TEXT["title"])
        self.root.configure(bg=COLORS["background"])
        self.root.resizable(False, False)

        self.words = get_words()

        self.secret = ""
        self.current_row = 0
        self.current_input = ""

        self.game_over = False

        self.tiles = []

        self.create_interface()
        self.new_word()

        self.root.bind("<KeyPress>", self.handle_key)

    # ======================================
    # Interface
    # ======================================

    def create_interface(self):

        self.title = tk.Label(
            self.root,
            text=TEXT["title"],
            font=("Arial", 30, "bold"),
            fg=COLORS["text"],
            bg=COLORS["background"]
        )

        self.title.pack(pady=(20, 15))

        self.board = tk.Frame(
            self.root,
            bg=COLORS["background"]
        )

        self.board.pack(padx=20, pady=10)

        for row in range(MAX_ATTEMPTS):

            tile_row = []

            for col in range(WORD_LENGTH):

                tile = tk.Label(
                    self.board,
                    text="",
                    width=3,
                    height=1,
                    font=FONT,
                    fg=COLORS["text"],
                    bg=COLORS["tile_empty"],
                    highlightbackground=COLORS["tile_border"],
                    highlightthickness=2
                )

                tile.grid(
                    row=row,
                    column=col,
                    padx=4,
                    pady=4,
                    ipadx=3,
                    ipady=7
                )

                tile_row.append(tile)

            self.tiles.append(tile_row)

        self.status = tk.Label(
            self.root,
            text="",
            font=("Arial", 12),
            fg=COLORS["text"],
            bg=COLORS["background"]
        )

        self.status.pack(pady=10)

        self.new_word_button = tk.Button(
            self.root,
            text=TEXT["new_word"],
            font=("Arial", 12, "bold"),
            fg=COLORS["text"],
            bg=COLORS["button"],
            activebackground=COLORS["button"],
            activeforeground=COLORS["text"],
            relief="flat",
            padx=20,
            pady=8,
            command=self.new_word
        )

        self.new_word_button.pack(pady=(5, 20))

    # ======================================
    # New game
    # ======================================

    def new_word(self):

        if not self.words:
            raise ValueError("Word list is empty.")

        if any(len(word) != WORD_LENGTH for word in self.words):
            raise ValueError("All words must contain exactly 5 characters.")

        self.secret = random.choice(self.words).lower()

        self.current_row = 0
        self.current_input = ""

        self.game_over = False

        self.status.config(text="")

        for row in range(MAX_ATTEMPTS):
            for col in range(WORD_LENGTH):

                tile = self.tiles[row][col]

                tile.config(
                    text="",
                    bg=COLORS["tile_empty"],
                    highlightbackground=COLORS["tile_border"]
                )

    # ======================================
    # Keyboard
    # ======================================

    def handle_key(self, event):

        if self.game_over:
            return

        if event.keysym == "BackSpace":

            self.remove_character()
            return

        if event.keysym == "Delete":

            self.clear_row()
            return

        if event.keysym == "Return":

            self.submit_word()
            return

        if len(event.char) == 1 and event.char.isalpha():

            self.add_character(event.char.lower())

    # ======================================
    # Character input
    # ======================================

    def add_character(self, character):

        if len(self.current_input) >= WORD_LENGTH:
            return

        self.current_input += character

        self.update_tile(
            self.current_row,
            len(self.current_input) - 1
        )

    def remove_character(self):

        if not self.current_input:
            return

        self.current_input = self.current_input[:-1]

        self.update_tile(
            self.current_row,
            len(self.current_input)
        )

    def clear_row(self):

        if not self.current_input:
            return

        for col in range(WORD_LENGTH):

            self.tiles[self.current_row][col].config(
                text="",
                bg=COLORS["tile_empty"],
                highlightbackground=COLORS["tile_border"]
            )

        self.current_input = ""

    # ======================================
    # Tile animation
    # ======================================

    def update_tile(self, row, col):

        tile = self.tiles[row][col]

        character = (
            self.current_input[col]
            if col < len(self.current_input)
            else ""
        )

        tile.config(
            text=character,
            bg=COLORS["tile_filled"]
        )

        if character:
            self.animate_tile(tile)

    def animate_tile(self, tile):

        sizes = [18, 20, 23, 21, 22]

        def animate(index):

            if index >= len(sizes):
                return

            tile.config(
                font=("Arial", sizes[index], "bold")
            )

            self.root.after(
                25,
                lambda: animate(index + 1)
            )

        animate(0)

    # ======================================
    # Word validation
    # ======================================

    def submit_word(self):

        if len(self.current_input) != WORD_LENGTH:
            return

        word = self.current_input

        try:
            is_valid = validate(word)
        except Exception:
            is_valid = False

        if not is_valid:
            self.status.config(text=TEXT["invalid_word"])
            return

        self.status.config(text="")

        self.check_word(word)

    # ======================================
    # Wordle algorithm
    # ======================================

    def check_word(self, word):

        result = ["absent"] * WORD_LENGTH

        remaining = list(self.secret)

        # First pass: correct positions

        for i in range(WORD_LENGTH):

            if word[i] == self.secret[i]:

                result[i] = "correct"
                remaining[i] = None

        # Second pass: correct characters, wrong positions

        for i in range(WORD_LENGTH):

            if result[i] == "correct":
                continue

            if word[i] in remaining:

                result[i] = "present"
                remaining[remaining.index(word[i])] = None

        # Display results

        self.animate_result(result)

    # ======================================
    # Result animation
    # ======================================

    def animate_result(self, result):

        def reveal(col):

            if col >= WORD_LENGTH:

                self.finish_attempt(result)
                return

            tile = self.tiles[self.current_row][col]

            tile.config(
                bg=COLORS[result[col]],
                highlightbackground=COLORS[result[col]]
            )

            self.root.after(
                180,
                lambda: reveal(col + 1)
            )

        reveal(0)

    # ======================================
    # Finish attempt
    # ======================================

    def finish_attempt(self, result):

        word = self.current_input

        if word == self.secret:

            self.status.config(text=TEXT["win"])
            self.game_over = True
            return

        self.current_row += 1
        self.current_input = ""

        if self.current_row >= MAX_ATTEMPTS:

            self.status.config(text=TEXT["lose"])
            self.game_over = True


# ==========================================
# Main
# ==========================================

def main():

    root = tk.Tk()

    Wordle(root)

    root.mainloop()


if __name__ == "__main__":
    main()
