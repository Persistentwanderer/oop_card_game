import Pile
import Strategy

class Player(): 
    def __init__(self, number, strategy="random"):
        self.strategies = {"random": Strategy.Random, "greedy": Strategy.Greedy, "tactical": Strategy.Tactical}

        self.player_number = number

        # Tracks the player's piles
        self._round_piles = {}
        # Sets the strategy for the initialised player
        self._strategy = None
        self.set_strategy(strategy)

    @property
    def strategy(self): 
        ## Was tempted to make it so that there would be more checking before letting others know the strategy but it's not actually important
        return self._strategy

    def set_strategy(self, strategy): 
        """Sets the player strategy based on the input string"""
        if strategy.lower() not in self.strategies: 
            raise NotImplementedError("I haven't implemented that yet")

        # How did it take me SO LONG to learn I could just do this
        self._strategy = self.strategies[strategy.lower()]()
        return self._strategy

    def choose_move(self, valid_moves, game_state=None):
        # Runs the strategy to return the move chosen
        return self._strategy.choose_move(valid_moves, game_state)

    def choose_card(self, source, game_state=None):
        # Runs the strategy to choose a card
        return self._strategy.choose_card(source, game_state)

    def add_round_pile(self, pile_name, visible=False, behaviour_on_empty=None):
        self._round_piles[pile_name] = Pile.Pile(visible, pile_name, behaviour_on_empty)

    def get_pile(self, pile_name):
        return self._round_piles.get(pile_name)

    def get_all_piles(self):
        """Returns a shallow dict copy of the player's piles for inspection."""
        return dict(self._round_piles)

    def reset_round_piles(self):
        self._round_piles = {}
        return self._round_piles

    def print_hand(self):
        for name, pile in self._round_piles.items():
            print(f"{name}: {pile}")

    def __contains__(self, pile_name):
        return pile_name in self._round_piles

    def __str__(self):
        return str(self.player_number)
        
class Dealer(Player):
    """Either a full non-player dealer that doesn't have a hand, or a normal player that happens to also be able to deal."""
    # this was a terrible decision
    def __init__(self, strategy="random", is_player=False, rotates=False):
        super().__init__("Dealer", strategy)
        self.is_player = is_player
        self.rotates = rotates

    def populate_pile(self, deck, destination):
        cards_to_add = deck.populate_from_deck()
        for card in cards_to_add:
            destination.add_card(card)
        return destination

    def shuffle_pile(self, pile):
        if not isinstance(pile, Pile.Pile):
            raise ValueError("Can only shuffle a Pile object.")
        return pile.shuffle()

    # ## Dealer logic section
    def deal_card(self, source, destination, card=None):
        if not isinstance(source, Pile.Pile) or not isinstance(destination, Pile.Pile):
            raise ValueError("Source and destination must be Pile objects.")
        card_drawn = source.draw_card(card)
        destination.add_card(card_drawn)
        return card_drawn

    def deal_cards(self, source, destination, card_input=1):
        cards_moved = []
        if isinstance(card_input, list):
            for c in card_input:
                if c in source:
                    cards_moved.append(self.deal_card(source, destination, c))
                else:
                    raise ValueError(f"Card {c} isn't in source pile {source.name}")
        elif isinstance(card_input, int):
            for _ in range(card_input):
                if len(source) == 0:
                    break
                cards_moved.append(self.deal_card(source, destination))
        else:
            raise ValueError("card_input needs to be a list of cards or an int.")
        return cards_moved

    def deal_to_all(self, source, destination_piles, quantum=1):
        cards_moved = []
        while len(source) > 0:
            for pile in destination_piles:
                if len(source) == 0:
                    break
                moved = self.deal_cards(source, pile, min(quantum, len(source)))
                cards_moved.extend(moved)
        return cards_moved

    def __str__(self):
        return "Dealer"