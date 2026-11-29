"""A polished, object-oriented Rock, Paper, Scissors desktop game."""

from __future__ import annotations

import random
import tkinter as tk
from enum import Enum
from tkinter import ttk
from typing import Optional


class Choice(Enum):
    """The three legal moves in Rock, Paper, Scissors."""

    ROCK = "Rock"
    PAPER = "Paper"
    SCISSORS = "Scissors"


class GameMode(Enum):
    """A match length. A target of None means the match has no end score."""

    FIRST_TO_3 = ("First to 3", 3)
    FIRST_TO_5 = ("First to 5", 5)
    UNLIMITED = ("Unlimited", None)

    def __init__(self, label: str, target_score: Optional[int]) -> None:
        self.label = label
        self.target_score = target_score

    @classmethod
    def from_label(cls, label: str) -> "GameMode":
        """Return a mode selected by its visible label, rejecting bad input."""
        for mode in cls:
            if mode.label == label:
                return mode
        raise ValueError("Choose First to 3, First to 5, or Unlimited mode.")


class Outcome(Enum):
    WIN = "Win"
    LOSE = "Lose"
    DRAW = "Draw"


class RoundResult:
    """Record of the choices and outcome of a single round."""

    def __init__(
        self,
        player_choice: Choice,
        computer_choice: Choice,
        outcome: Outcome,
    ) -> None:
        self.player_choice = player_choice
        self.computer_choice = computer_choice
        self.outcome = outcome


class RockPaperScissors:
    """Game rules and match state, independent of the graphical interface."""

    _BEATS = {
        Choice.ROCK: Choice.SCISSORS,
        Choice.SCISSORS: Choice.PAPER,
        Choice.PAPER: Choice.ROCK,
    }

    def __init__(
        self,
        mode: GameMode = GameMode.FIRST_TO_3,
        rng: Optional[random.Random] = None,
    ) -> None:
        if not isinstance(mode, GameMode):
            raise ValueError("mode must be a GameMode value")
        self._mode = mode
        # A separate Random instance keeps the model independent and testable.
        self._rng = rng if rng is not None else random.Random()
        self.reset()

    @property
    def mode(self) -> GameMode:
        return self._mode

    @property
    def player_score(self) -> int:
        return self._player_score

    @property
    def computer_score(self) -> int:
        return self._computer_score

    @property
    def rounds_played(self) -> int:
        return self._rounds_played

    @property
    def winner(self) -> Optional[str]:
        """The match winner ("player" or "computer"), or None while playing."""
        return self._winner

    @property
    def is_over(self) -> bool:
        return self._winner is not None

    def play(self, player_choice: Choice) -> RoundResult:
        """Play one round, validate the player's move, and update match state."""
        if not isinstance(player_choice, Choice):
            raise ValueError("player_choice must be Rock, Paper, or Scissors")
        if self.is_over:
            raise RuntimeError("The match is over. Start a new match to continue.")

        computer_choice = self._rng.choice(tuple(Choice))
        if player_choice is computer_choice:
            outcome = Outcome.DRAW
        elif self._BEATS[player_choice] is computer_choice:
            outcome = Outcome.WIN
            self._player_score += 1
        else:
            outcome = Outcome.LOSE
            self._computer_score += 1

        self._rounds_played += 1
        self._update_winner()
        return RoundResult(player_choice, computer_choice, outcome)

    def reset(self) -> None:
        """Start a fresh match in the current mode."""
        self._player_score = 0
        self._computer_score = 0
        self._rounds_played = 0
        self._winner: Optional[str] = None

    def _update_winner(self) -> None:
        target = self._mode.target_score
        if target is None:
            return
        if self._player_score >= target:
            self._winner = "player"
        elif self._computer_score >= target:
            self._winner = "computer"


class GameGUI:
    """Tkinter screens, styling, and event handlers for the game."""

    COLORS = {
        "background": "#0B1020",
        "surface": "#121A2C",
        "surface_alt": "#19243A",
        "text": "#F4F6FC",
        "muted": "#9AA7BD",
        "accent": "#7886FF",
        "accent_hover": "#6674EC",
        "green": "#39D49A",
        "red": "#FF7180",
        "yellow": "#F2C66D",
        "rock": "#7786FF",
        "paper": "#32C7B4",
        "scissors": "#F2B45D",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Rock, Paper, Scissors")
        self.root.geometry("1000x720")
        self.root.minsize(850, 640)
        self.root.configure(bg=self.COLORS["background"])
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self._configure_styles()
        self._game: Optional[RockPaperScissors] = None
        self._mode_selection = tk.StringVar(value=GameMode.FIRST_TO_3.label)
        self._screen: Optional[ttk.Frame] = None
        self._choice_buttons: list[ttk.Button] = []
        self._show_menu()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background=self.COLORS["background"])
        style.configure("Card.TFrame", background=self.COLORS["surface"])
        style.configure("Inner.TFrame", background=self.COLORS["surface_alt"])
        style.configure(
            "Body.TLabel",
            background=self.COLORS["background"],
            foreground=self.COLORS["text"],
            font=("Segoe UI", 11),
        )
        style.configure(
            "Muted.TLabel",
            background=self.COLORS["background"],
            foreground=self.COLORS["muted"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Card.TLabel",
            background=self.COLORS["surface"],
            foreground=self.COLORS["text"],
            font=("Segoe UI", 11),
        )
        style.configure(
            "CardMuted.TLabel",
            background=self.COLORS["surface"],
            foreground=self.COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "Title.TLabel",
            background=self.COLORS["background"],
            foreground=self.COLORS["text"],
            font=("Segoe UI", 34, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=self.COLORS["background"],
            foreground=self.COLORS["muted"],
            font=("Segoe UI", 12),
        )
        style.configure(
            "Score.TLabel",
            background=self.COLORS["surface"],
            foreground=self.COLORS["text"],
            font=("Segoe UI", 36, "bold"),
        )
        style.configure(
            "Accent.TButton",
            background=self.COLORS["accent"],
            foreground=self.COLORS["text"],
            borderwidth=0,
            padding=(20, 12),
            font=("Segoe UI", 11, "bold"),
        )
        style.map("Accent.TButton", background=[("active", self.COLORS["accent_hover"])])
        style.configure(
            "Secondary.TButton",
            background=self.COLORS["surface_alt"],
            foreground=self.COLORS["text"],
            borderwidth=0,
            padding=(16, 10),
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Secondary.TButton", background=[("active", "#24324D")])
        style.configure(
            "Mode.TRadiobutton",
            background=self.COLORS["surface"],
            foreground=self.COLORS["text"],
            font=("Segoe UI", 10, "bold"),
            padding=(14, 12),
        )
        style.map(
            "Mode.TRadiobutton",
            background=[("selected", self.COLORS["surface_alt"]), ("active", self.COLORS["surface_alt"])],
            foreground=[("selected", self.COLORS["text"])],
        )

    def _replace_screen(self) -> ttk.Frame:
        if self._screen is not None:
            self._screen.destroy()
        self._screen = ttk.Frame(self.root, style="App.TFrame", padding=36)
        self._screen.grid(row=0, column=0, sticky="nsew")
        self._screen.grid_columnconfigure(0, weight=1)
        return self._screen

    def _show_menu(self) -> None:
        screen = self._replace_screen()
        screen.grid_rowconfigure(0, weight=1)
        content = ttk.Frame(screen, style="App.TFrame")
        content.grid(row=0, column=0)
        content.grid_columnconfigure(0, weight=1)

        ttk.Label(content, text="✦  THE CLASSIC GAME", style="Muted.TLabel").grid(
            row=0, column=0, pady=(0, 16)
        )
        ttk.Label(content, text="Rock, Paper,\nScissors", style="Title.TLabel", justify="center").grid(
            row=1, column=0, pady=(0, 12)
        )
        ttk.Label(
            content,
            text="A quick match of instinct, timing, and a little luck.",
            style="Subtitle.TLabel",
        ).grid(row=2, column=0, pady=(0, 30))

        mode_card = ttk.Frame(content, style="Card.TFrame", padding=(20, 16))
        mode_card.grid(row=3, column=0, sticky="ew", pady=(0, 22))
        ttk.Label(mode_card, text="CHOOSE MATCH LENGTH", style="CardMuted.TLabel").grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 10)
        )
        for column, mode in enumerate(GameMode):
            ttk.Radiobutton(
                mode_card,
                text=mode.label,
                value=mode.label,
                variable=self._mode_selection,
                style="Mode.TRadiobutton",
            ).grid(row=1, column=column, sticky="ew", padx=(0 if column == 0 else 6, 0))
            mode_card.grid_columnconfigure(column, weight=1)

        ttk.Button(content, text="Start Game", style="Accent.TButton", command=self._start_game).grid(
            row=4, column=0, sticky="ew", pady=(0, 10)
        )
        menu_buttons = ttk.Frame(content, style="App.TFrame")
        menu_buttons.grid(row=5, column=0, sticky="ew")
        menu_buttons.grid_columnconfigure((0, 1), weight=1)
        ttk.Button(
            menu_buttons,
            text="Instructions",
            style="Secondary.TButton",
            command=self._show_instructions,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ttk.Button(
            menu_buttons,
            text="Exit",
            style="Secondary.TButton",
            command=self.root.destroy,
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

    def _show_instructions(self) -> None:
        screen = self._replace_screen()
        screen.grid_rowconfigure(0, weight=1)
        card = ttk.Frame(screen, style="Card.TFrame", padding=32)
        card.grid(row=0, column=0, sticky="nsew", padx=40, pady=30)
        card.grid_columnconfigure(0, weight=1)
        ttk.Label(card, text="How to play", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        # The instructions use a native Tk label so the dark card color is consistent.
        instructions = (
            "Choose Rock, Paper, or Scissors. The computer makes a random choice, "
            "then the round winner is shown.\n\n"
            "• Rock beats Scissors\n"
            "• Scissors beats Paper\n"
            "• Paper beats Rock\n"
            "• Matching choices make a draw; neither score changes\n\n"
            "First to 3 and First to 5 end when that player reaches the target. "
            "Unlimited mode keeps going. Reset Score starts the current mode over, "
            "and Play Again is available after you have played a round."
        )
        tk.Label(
            card,
            text=instructions,
            background=self.COLORS["surface"],
            foreground=self.COLORS["muted"],
            justify="left",
            anchor="nw",
            wraplength=650,
            font=("Segoe UI", 12),
        ).grid(row=1, column=0, sticky="ew", pady=(20, 28))
        ttk.Button(card, text="Back to Menu", style="Accent.TButton", command=self._show_menu).grid(
            row=2, column=0, sticky="w"
        )

    def _start_game(self) -> None:
        try:
            mode = GameMode.from_label(self._mode_selection.get())
        except ValueError as error:
            # Keep input validation close to the GUI action that consumes the value.
            self._show_validation_message(str(error))
            return
        self._game = RockPaperScissors(mode)
        self._show_game()

    def _show_validation_message(self, message: str) -> None:
        # Current selections are always valid, but this gives invalid UI state a clear response.
        from tkinter import messagebox

        messagebox.showerror("Invalid selection", message, parent=self.root)

    def _show_game(self) -> None:
        assert self._game is not None
        screen = self._replace_screen()
        screen.grid_rowconfigure(1, weight=1)

        header = ttk.Frame(screen, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        header.grid_columnconfigure(1, weight=1)
        ttk.Button(header, text="‹  Menu", style="Secondary.TButton", command=self._show_menu).grid(
            row=0, column=0, sticky="w"
        )
        self._mode_label = ttk.Label(header, text=self._game.mode.label.upper(), style="Muted.TLabel")
        self._mode_label.grid(row=0, column=1, sticky="e")

        content = ttk.Frame(screen, style="App.TFrame")
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure((0, 1), weight=1, uniform="score")

        title_area = ttk.Frame(content, style="App.TFrame")
        title_area.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        ttk.Label(title_area, text="Make your move", style="Title.TLabel").pack()
        ttk.Label(title_area, text="Choose a move to play the next round.", style="Subtitle.TLabel").pack(
            pady=(6, 0)
        )

        score_area = ttk.Frame(content, style="App.TFrame")
        score_area.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        score_area.grid_columnconfigure((0, 1), weight=1, uniform="scorecards")
        self._player_score_label = self._score_card(score_area, 0, "YOU", "#7886FF")
        self._computer_score_label = self._score_card(score_area, 1, "COMPUTER", "#32C7B4")

        battle = ttk.Frame(content, style="Card.TFrame", padding=(24, 16))
        battle.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        battle.grid_columnconfigure((0, 1, 2), weight=1)
        tk.Label(
            battle,
            text="YOUR MOVE\n—",
            name="player_choice",
            background=self.COLORS["surface"],
            foreground=self.COLORS["text"],
            justify="center",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="ew")
        self._player_choice_label = battle.children["player_choice"]
        self._result_label = tk.Label(
            battle,
            text="READY?",
            background=self.COLORS["surface"],
            foreground=self.COLORS["yellow"],
            justify="center",
            font=("Segoe UI", 14, "bold"),
        )
        self._result_label.grid(row=0, column=1, sticky="ew", padx=8)
        self._computer_choice_label = tk.Label(
            battle,
            text="COMPUTER\n—",
            background=self.COLORS["surface"],
            foreground=self.COLORS["text"],
            justify="center",
            font=("Segoe UI", 12, "bold"),
        )
        self._computer_choice_label.grid(row=0, column=2, sticky="ew")

        choice_area = ttk.Frame(content, style="App.TFrame")
        choice_area.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        choice_area.grid_columnconfigure((0, 1, 2), weight=1, uniform="moves")
        self._choice_buttons = []
        choice_colors = ("rock", "paper", "scissors")
        for column, (choice, color_name) in enumerate(zip(Choice, choice_colors)):
            color = self.COLORS[color_name]
            button_style = f"{choice.value}.TButton"
            style = ttk.Style(self.root)
            style.configure(
                button_style,
                background=color,
                foreground=self.COLORS["background"],
                borderwidth=0,
                padding=(14, 18),
                font=("Segoe UI", 13, "bold"),
            )
            style.map(button_style, background=[("active", color), ("disabled", self.COLORS["surface_alt"])])
            button = ttk.Button(
                choice_area,
                text=choice.value,
                style=button_style,
                command=lambda selected=choice: self._play_round(selected),
            )
            button.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 6, 0))
            self._choice_buttons.append(button)

        controls = ttk.Frame(content, style="App.TFrame")
        controls.grid(row=4, column=0, columnspan=2, sticky="ew")
        controls.grid_columnconfigure((0, 1), weight=1)
        self._reset_button = ttk.Button(
            controls,
            text="Reset Score",
            style="Secondary.TButton",
            command=self._reset_score,
        )
        self._reset_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self._play_again_button = ttk.Button(
            controls,
            text="Play Again",
            style="Secondary.TButton",
            command=self._play_again,
            state="disabled",
        )
        self._play_again_button.grid(row=0, column=1, sticky="ew", padx=(5, 0))

    def _score_card(self, parent: ttk.Frame, column: int, title: str, accent: str) -> ttk.Label:
        card = ttk.Frame(parent, style="Card.TFrame", padding=(18, 12))
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 6, 0))
        ttk.Label(card, text=title, style="CardMuted.TLabel").pack()
        score = ttk.Label(card, text="0", style="Score.TLabel", foreground=accent)
        score.pack(pady=(2, 0))
        return score

    def _play_round(self, choice: Choice) -> None:
        if self._game is None:
            return
        try:
            result = self._game.play(choice)
        except (ValueError, RuntimeError) as error:
            self._show_validation_message(str(error))
            return

        self._player_score_label.configure(text=str(self._game.player_score))
        self._computer_score_label.configure(text=str(self._game.computer_score))
        self._player_choice_label.configure(text=f"YOUR MOVE\n{result.player_choice.value.upper()}")
        self._computer_choice_label.configure(text=f"COMPUTER\n{result.computer_choice.value.upper()}")

        if result.outcome is Outcome.WIN:
            result_text, result_color = "ROUND WON", self.COLORS["green"]
        elif result.outcome is Outcome.LOSE:
            result_text, result_color = "ROUND LOST", self.COLORS["red"]
        else:
            result_text, result_color = "DRAW", self.COLORS["yellow"]

        # Unlimited matches have no finish event, so allow a replay after round one.
        self._play_again_button.configure(state="normal")

        if self._game.is_over:
            if self._game.winner == "player":
                result_text = "MATCH WON!"
                result_color = self.COLORS["green"]
            else:
                result_text = "MATCH LOST"
                result_color = self.COLORS["red"]
            for button in self._choice_buttons:
                button.configure(state="disabled")

        self._result_label.configure(text=result_text, foreground=result_color)

    def _reset_score(self) -> None:
        if self._game is None:
            return
        self._game.reset()
        self._player_score_label.configure(text="0")
        self._computer_score_label.configure(text="0")
        self._player_choice_label.configure(text="YOUR MOVE\n—")
        self._computer_choice_label.configure(text="COMPUTER\n—")
        self._result_label.configure(text="SCORE RESET · YOUR MOVE", foreground=self.COLORS["yellow"])
        self._play_again_button.configure(state="disabled")
        for button in self._choice_buttons:
            button.configure(state="normal")

    def _play_again(self) -> None:
        # Starting again keeps the selected match length but clears every score.
        self._reset_score()


def main() -> None:
    """Create the Tkinter root window and start its event loop."""
    root = tk.Tk()
    GameGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
