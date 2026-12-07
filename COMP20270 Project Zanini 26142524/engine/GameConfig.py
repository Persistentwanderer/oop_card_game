import yaml
import Pile


class GameConfig:
    """Loads and validates the YAML game file so that I don't want to die when I see the Game.py file."""

    def __init__(self, game_file):
        if not game_file:
            raise ValueError("No game YAML file provided.")

        with open(str(game_file), "r", encoding="utf-8") as f:
            self._game_yaml = yaml.safe_load(f) or {}

        ### Metadata
        metadata = self._game_yaml.get("game_metadata") or {}
        self.name = metadata.get("name") or "Unnamed Game"
        self.cover_art = metadata.get("cover_art") or ""

        ### Player & strategy details
        player_config = self._game_yaml.get("player_config") or {}
        self.valid_player_counts = player_config.get("valid_player_counts") or []
        strategies = player_config.get("valid_strategies") or self._game_yaml.get("valid_strategies") or ["random"]
        self.valid_strategies = [s.lower() for s in strategies]

        ### Dealer details
        dealer = self._game_yaml.get("dealer_config") or {}
        self.dealer_enabled = bool(dealer.get("dealer_enabled", False))
        self.dealer_rotates = bool(dealer.get("dealer_rotates", False))
        self.dealer_player = bool(dealer.get("dealer_player", False))
        self.dealer_strategy = (dealer.get("dealer_strategy") or "random").lower()

        ### Deck Config
        self.deck = self.set_deck(self._game_yaml.get("deck_config") or {})

        ### Base card rankings
        card_config = self._game_yaml.get("card_config") or {}
        self.base_value_ranking = card_config.get("base_value_ranking") or []
        self.base_suit_ranking = card_config.get("base_suit_ranking") or []
        self.card_effects = card_config.get("card_effects") or []

        ### Trumps - never got it working
        trump_config = card_config.get("trump_config") or {}
        self.trumps_enabled = bool(trump_config.get("trumps_enabled", False))
        self.trump_suit = trump_config.get("trump_suit", None)

        ### Play Rules
        play_rules = self._game_yaml.get("play_rules") or {}
        self.attribute_ranking_order = play_rules.get("attribute_ranking_order") or ["value"]
        self.beat_previous_by = play_rules.get("beat_previous_by") or "any"

        ### Match Setter
        match_rules = self._game_yaml.get("session_setter") or self._game_yaml.get("session_config") or {}
        self.game_end_condition = match_rules.get("game_end_condition") or {}
        self.game_win_conditions = match_rules.get("game_win_conditions") or {}
        self.round_win_by = match_rules.get("round_win_by") or "most_cards"

        ### Round Setter
        rounds_config = self._game_yaml.get("rounds_config") or {}
        self.pre_round_actions = rounds_config.get("pre_round_actions") or []
        self.round_end_conditions = rounds_config.get("round_end_conditions") or []
        self.round_flow = rounds_config.get("round_flow") or []

    def set_deck(self, deck_config):
        # Leaving these as attributes in case we need to check legal cards mid-game later
        self.legal_cards = deck_config.get("legal_cards") or {}
        self.legal_values = self.legal_cards.get("values") or {}
        self.legal_suits = self.legal_cards.get("suits") or {}

        card_array = deck_config.get("card_array")

        # By default, builds up a card array of every possible combination of cards
        if not card_array:
            num_decks = deck_config.get("number_of_decks") or 1
            card_array = []
            for _ in range(num_decks):
                for suit in self.legal_suits:
                    for val in self.legal_values:
                        card_array.append([val, suit])

        illegal = self.check_for_illegal_cards(card_array)
        if not illegal:
            return Pile.Deck(card_array, deck_config.get("visible", True))
        raise ValueError(f"Illegal Cards: {illegal}")

    def check_for_illegal_cards(self, card_list):
        """Function that takes an input card_list, and returns a list of illegal cards if any, and None if all cards are legal... just in case you like me spent like half an hour trying to figure out why evaluations were wonky."""
        illegal = []
        for card in card_list:
            if card[0] not in self.legal_values or card[1] not in self.legal_suits:
                illegal.append(card)
        if illegal != []:
            return illegal
        return None