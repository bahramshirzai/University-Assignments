"""Automated checks for the Rock, Paper, Scissors game model."""

import unittest

from rps_game import Choice, GameMode, Outcome, RockPaperScissors


class FixedRandom:
    """A tiny predictable replacement for random.Random in model tests."""

    def __init__(self, choices):
        self._choices = iter(choices)

    def choice(self, options):
        selected = next(self._choices)
        if selected not in options:
            raise AssertionError("The fake random choice was not a legal option")
        return selected


class RockPaperScissorsTests(unittest.TestCase):
    def test_all_three_winning_combinations(self):
        cases = (
            (Choice.ROCK, Choice.SCISSORS),
            (Choice.SCISSORS, Choice.PAPER),
            (Choice.PAPER, Choice.ROCK),
        )
        for player, computer in cases:
            with self.subTest(player=player, computer=computer):
                game = RockPaperScissors(rng=FixedRandom([computer]))
                round_result = game.play(player)
                self.assertEqual(round_result.outcome, Outcome.WIN)
                self.assertEqual(game.player_score, 1)
                self.assertEqual(game.computer_score, 0)

    def test_loss_and_draw_have_expected_scores(self):
        game = RockPaperScissors(
            rng=FixedRandom([Choice.PAPER, Choice.ROCK])
        )
        lost_round = game.play(Choice.ROCK)
        draw_round = game.play(Choice.ROCK)
        self.assertEqual(lost_round.outcome, Outcome.LOSE)
        self.assertEqual(draw_round.outcome, Outcome.DRAW)
        self.assertEqual(game.player_score, 0)
        self.assertEqual(game.computer_score, 1)
        self.assertEqual(game.rounds_played, 2)

    def test_first_to_three_ends_and_rejects_extra_round(self):
        game = RockPaperScissors(
            GameMode.FIRST_TO_3,
            FixedRandom([Choice.SCISSORS] * 3),
        )
        for _ in range(3):
            game.play(Choice.ROCK)
        self.assertTrue(game.is_over)
        self.assertEqual(game.winner, "player")
        with self.assertRaises(RuntimeError):
            game.play(Choice.ROCK)

    def test_computer_can_win_first_to_five(self):
        game = RockPaperScissors(
            GameMode.FIRST_TO_5,
            FixedRandom([Choice.PAPER] * 5),
        )
        for _ in range(5):
            game.play(Choice.ROCK)
        self.assertTrue(game.is_over)
        self.assertEqual(game.winner, "computer")
        self.assertEqual(game.computer_score, 5)

    def test_unlimited_mode_never_declares_a_match_winner(self):
        game = RockPaperScissors(
            GameMode.UNLIMITED,
            FixedRandom([Choice.SCISSORS] * 6),
        )
        for _ in range(6):
            game.play(Choice.ROCK)
        self.assertFalse(game.is_over)
        self.assertIsNone(game.winner)

    def test_reset_clears_scores_and_match_state(self):
        game = RockPaperScissors(
            rng=FixedRandom([Choice.SCISSORS] * 3 + [Choice.PAPER])
        )
        for _ in range(3):
            game.play(Choice.ROCK)
        game.reset()
        self.assertEqual((game.player_score, game.computer_score), (0, 0))
        self.assertEqual(game.rounds_played, 0)
        self.assertFalse(game.is_over)
        self.assertEqual(game.play(Choice.ROCK).outcome, Outcome.LOSE)

    def test_invalid_choice_and_mode_are_rejected(self):
        game = RockPaperScissors()
        with self.assertRaises(ValueError):
            game.play("lizard")
        with self.assertRaises(ValueError):
            RockPaperScissors("First to 3")
        with self.assertRaises(ValueError):
            GameMode.from_label("Best of 7")


if __name__ == "__main__":
    unittest.main(verbosity=2)
