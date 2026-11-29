# Rock, Paper, Scissors

A desktop Rock, Paper, Scissors game built with Python 3 and Tkinter. It uses an object-oriented game model, a dark Tkinter interface, and Python's `random` module for computer moves. It has First to 3, First to 5, and Unlimited modes.

## Run it on Windows

1. Install Python 3 from [python.org](https://www.python.org/downloads/windows/) if it is not already installed. During setup, enable **Add Python to PATH**. Tkinter is included with the standard Windows Python installer.
2. Open PowerShell in this project folder.
3. Start the game:

   ```powershell
   py -3 rps_game.py
   ```

   If the `py` launcher is unavailable, use `python rps_game.py`.

No third-party packages are required.

## Check the game model

Run the automated checks from this folder:

```powershell
py -3 -m unittest -v
```

The checks cover all winning combinations, losses, draws, both match limits, unlimited mode, score resets, and invalid input.

## How to play

Select a match length on the main screen, then choose Rock, Paper, or Scissors each round. First to 3 and First to 5 finish when a player reaches that score. Unlimited mode continues until you choose **Reset Score** or leave the game. A draw does not change either score. **Play Again** becomes available after you have played a round and starts a fresh match in the same mode.

## Code walkthrough

### 1. Imports and the choice types

`rps_game.py` imports `random` for the computer's move and `tkinter`/`ttk` for the desktop interface. `Choice` is an `Enum` with exactly three legal moves. Using an enum makes it harder to accidentally pass an unsupported move such as `"Lizard"` into the game.

`GameMode` stores a user-facing label and a target score. First to 3 has target `3`, First to 5 has target `5`, and Unlimited has target `None`. `from_label` converts the visible menu selection to a mode and raises `ValueError` for invalid input.

`Outcome` names the three possible round results. `RoundResult` groups the player's choice, the computer's choice, and the outcome into one object returned after each round.

### 2. `RockPaperScissors`: game rules and match state

This class does not create windows or buttons. It owns the state of one match: the mode, both scores, round count, and current winner. These values are stored as instance attributes. The underscore prefix on fields such as `_player_score` signals that callers should use the read-only properties (`player_score`, `computer_score`, and so on) rather than editing internal state directly.

The `_BEATS` dictionary encodes the rules. For example, `_BEATS[Choice.ROCK]` is `Choice.SCISSORS`.

`play(player_choice)` first validates that its argument is a `Choice` and that the match is still active. It asks the random generator for a computer move, compares the moves, changes only the winning player's score, increments the round count, checks whether someone reached the target, and returns a `RoundResult`.

`_update_winner()` leaves Unlimited mode open-ended. In the other modes it records the first player to reach the target. Once the match is over, `play()` raises `RuntimeError` so the interface cannot quietly add extra rounds to a finished match.

`reset()` clears both scores, the round count, and the winner while preserving the selected mode.

### 3. Random computer choices

The constructor creates a private `random.Random` object. Each round, `self._rng.choice(tuple(Choice))` selects one item uniformly from Rock, Paper, and Scissors. Each item has a one-in-three chance on each call; previous rounds do not affect the next choice. The constructor can also accept a random generator, which lets the automated checks supply predictable choices without changing the real game behavior.

### 4. `GameGUI`: screens, styling, and events

`GameGUI` owns the Tkinter presentation. Its constructor configures the root window and color styles, creates the mode selection variable, then displays the main menu. `_replace_screen()` removes the previous screen and creates a fresh frame, keeping menu, instructions, and game layouts separate.

`_show_menu()` lays out the title, mode radio buttons, and Start Game, Instructions, and Exit buttons. Tkinter's `StringVar` holds the selected match length. `_start_game()` validates that value, creates a `RockPaperScissors` object for the chosen mode, and displays the game screen.

`_show_game()` creates the score cards, choice display, and move buttons. Each move button is connected to `_play_round()` through its `command` callback. A callback is a function Tkinter calls when the user clicks a button. The `lambda selected=choice` captures the correct choice for that particular button.

`_play_round()` sends the selected `Choice` to the model, updates both displayed scores and choices, and colors the result green, red, or yellow for win, loss, or draw. When the target score is reached, it announces the match winner and disables move buttons. Play Again becomes available after the first round, including in Unlimited mode. Reset Score and Play Again both clear the current match and preserve its mode.

`_show_instructions()` displays the rules, `_reset_score()` resets model and screen state together, and `_play_again()` starts another match in the same mode. The small `main()` function creates the root window and calls `mainloop()`. Tkinter's event loop waits for user actions and dispatches the matching callbacks.

### 5. Object-oriented programming used here

- **Classes and objects:** `RockPaperScissors` models a match, `GameGUI` models the interface, and enums/`RoundResult` model game data. The program creates objects from these class definitions.
- **Constructors:** Each `__init__` method initializes the object's state.
- **Instance attributes:** Scores belong to a particular game object; widgets and screen state belong to a particular GUI object.
- **Encapsulation:** The game model keeps mutable state in underscore-prefixed attributes and exposes read-only properties. The GUI calls the model's methods instead of changing scores itself.
- **Separation of responsibilities:** The model knows rules and scores; the GUI handles presentation and click events. This makes the game logic testable without clicking through a window.

### 6. How the score system works

Only a round win increments a score. A loss increments the computer's score, and a draw increments neither score. After every round the model checks the selected target. A player reaching 3 or 5 wins ends that match; Unlimited mode has no target. The GUI reads the model's score properties to refresh the score labels, so the displayed values follow the single source of truth in the game model.

### 7. Possible professor questions

**Q: Why separate the game model and GUI?**  
A: It keeps rules independent from presentation. The model can be tested directly, and the GUI can change without rewriting the rules.

**Q: Why use an enum for choices?**  
A: It restricts moves to the three valid values and makes comparisons clear and reliable.

**Q: How does the computer make a choice?**  
A: `random.Random.choice()` selects one member from the tuple of `Choice` values with equal probability.

**Q: How do you determine who wins a round?**  
A: First check whether both choices match. Otherwise look up what the player's choice beats in `_BEATS`; if that is the computer's choice, the player wins. If not, the computer wins.

**Q: Why doesn't a draw add a point?**  
A: The scoring code increments a score only in the win and lose branches. The draw branch reports the result but leaves scores unchanged.

**Q: How does First to 3 differ from Unlimited?**  
A: First to 3 has a target score of 3 and records a winner when reached. Unlimited has no target (`None`), so `_update_winner()` leaves it active.

**Q: What is encapsulation in this project?**  
A: Match state is held inside `RockPaperScissors`. Callers inspect scores through properties and change state through `play()` or `reset()` instead of assigning score fields directly.

**Q: What does the button `command` option do?**  
A: It registers a callback. When the button is clicked, Tkinter calls that method; the method updates the model and then the visible labels.

**Q: Why inject a random generator into the model?**  
A: Normal play uses a real random generator, while tests can pass a predictable generator. This makes outcomes repeatable and lets each rule be checked precisely.

**Q: What does exception handling protect?**  
A: The model raises clear exceptions for invalid moves and attempts to play after a match has ended. The GUI catches those expected errors and presents a useful message instead of crashing.
