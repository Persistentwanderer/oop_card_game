from pathlib import Path
import yaml
import Game


class GamePicker:
    """Looks for game YAML files in the games folder, sets up the players, and starts the game."""

    def __init__(self, games_dir=None):
        self._games = {}
        self._current_game = None
        self.players = []

        # Defaults to the /games folder one level up from /engine
        self._games_directory = (
            Path(games_dir) if games_dir else Path(__file__).resolve().parent.parent / "games"
        )
        self.find_games(self._games_directory)

    @property
    def games(self):
        return dict(self._games)

    def find_games(self, games_dir):
        """Goes through games_dir and loads any valid YAML game files."""
        games_path = Path(games_dir)

        # checks only for yaml files
        for game_file in games_path.rglob("*.yaml"):
            with open(game_file, "r", encoding="utf-8") as f:
                game = yaml.safe_load(f)

            # Checks for metadata in the yaml file and discards it not.
            if not isinstance(game, dict) or "game_metadata" not in game:
                continue

            metadata = game.get("game_metadata") or {}
            game_name = metadata.get("name")
            if not game_name:
                continue

            if game_name in self._games:
                # Prompting to replace an existing game if two games share the same name.
                replace = input(
                    f"There is already a game called {game_name} loaded.\n"
                    f"Do you wish to replace it? (Y/N): "
                ).strip().lower()
                if replace != "y":
                    continue

            game_config = game.get("game_config") or {}
            player_config = game.get("player_config") or game_config.get("player_config") or {}
            valid_counts = player_config.get("valid_player_counts") or player_config.get("player_range") or []

            # Grab valid_strategies from YAML for picker to see
            raw_strategies = (
                player_config.get("valid_strategies")
                or game_config.get("valid_strategies")
                or game.get("valid_strategies")
                or ["random"]
            )
            valid_strategies = [s.lower() for s in raw_strategies]

            self._games[game_name] = {
                "name": game_name,
                "game_art": metadata.get("cover_art"),
                "game_file": game_file,
                "valid_player_counts": valid_counts,
                "valid_strategies": valid_strategies,
                "game_config": game_config,
            }

    def change_directory(self, new_dir=None):
        """Changes the games folder and reloads the games."""
        if not isinstance(new_dir, (str, Path)):
            raise TypeError("You must enter a string or Path.")
        if not str(new_dir).strip():
            raise ValueError("You cannot enter an empty directory when setting a new directory.")

        new_path = Path(new_dir).expanduser().resolve()
        if not new_path.is_dir():
            raise FileNotFoundError(f"That directory doesn't exist: {new_path}")

        self._games_directory = new_path
        self._games = {}
        self.find_games(self._games_directory)

    def choose_game(self):
        """Prints out the loaded games and lets the user pick one."""
        if not self._games:
            raise ValueError(f"No valid YAML games found in {self._games_directory}")

        game_names = list(self._games.keys())
        print("\nAvailable games:")
        for idx, name in enumerate(game_names, start=1):
            print(f"  {idx}. {name}")

        while True:
            choice = input("Pick a game by number or name: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(game_names):
                return game_names[int(choice) - 1]
            if choice in self._games:
                return choice
            print("Couldn't find that game, try again.")

    def set_players(self, chosen_game):
        """Asks for the player count and strategies, and saves them as (number, strategy) tuples."""
        if chosen_game not in self._games:
            raise ValueError(f"Game '{chosen_game}' isn't loaded.")

        game_entry = self._games[chosen_game]
        valid_counts = game_entry["valid_player_counts"]
        valid_strategies = game_entry["valid_strategies"]

        # Keep asking until they enter an actual int that fits this game's player counts
        while True:
            raw_count = input(f"Enter the amount of players {valid_counts}: ").strip()
            try:
                player_count = int(raw_count)
            except ValueError:
                print("Please enter a whole number.")
                continue

            if not valid_counts or player_count in valid_counts:
                break
            print(f"The number you entered isn't valid for {chosen_game}. Allowed: {valid_counts}")

        # Using tuples so they unpack straight into Player(number, strategy) inside Game
        self.players = []
        strategy_options = ", ".join(s.capitalize() for s in valid_strategies)

        for i in range(1, player_count + 1):
            while True:
                strategy = input(f"Player {i} strategy ({strategy_options}): ").strip().lower()
                if strategy in valid_strategies:
                    self.players.append((i, strategy))
                    break
                print(f"Not valid for {chosen_game}, pick from: {strategy_options}")

        return self.players

    def start_game(self, chosen_game=None):
        """Starts the chosen game from its YAML file."""
        if not chosen_game:
            chosen_game = self.choose_game()

        if chosen_game not in self._games:
            raise ValueError(f"Game '{chosen_game}' isn't loaded.")

        if not self.players:
            self.set_players(chosen_game)

        game_file = self._games[chosen_game]["game_file"]
        self._current_game = Game.Game(game_file, self.players, 0)
        self._current_game.new_game_session()
        return self._current_game

if __name__ == "__main__":
    picker = GamePicker()
    picker.start_game()