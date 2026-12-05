import Game
import Strategy
import Pile
import Card

class Player(): 
    def __init__(self, number, strategy="random"):
        self.player_number = number

        self.strategy = self.set_strategy(strategy)
        self._round_piles = {}
        # Futurecasting
        # if hand_config: 
        #     for hand in hand_config: 
        #         self._hands.update(hand)


    # def __getattribute__():
        
    def strategy(self): 
        return self.strategy

    def set_strategy(self, strategy): 
        print(strategy)
        if strategy.lower() == "random": 
            self.strategy = Strategy.Random()
        # if strategy.lower() == "greedy": 
        #     self._strategy = Strategy.Greedy()
        # if strategy.lower() == "tactical": 
        #     self._strategy = Strategy.tactical()

        return self.strategy

    # def __setattr__():
    #     return self.hand
    # def __setattr__(): 

    def __getitem__(self, pile_name): 
        return self._round_piles.get(pile_name)

    def __setitem__(self, pile): 
        if pile in self._round_piles: 
            return NotImplementedError("Your pile already exists, and we haven't figured out the logic around maintaining hands from round to round.")
        else: 
            self._round_piles.update({pile: Pile.Pile()})
            return self._round_piles.get(pile_name)

    def add_round_pile(self, pile): 
        self._round_piles.update({pile: Pile.Pile()})

    def reset_round_piles(self): 
        self._round_piles = {}
        return self._round_piles

    # def add_card_to_hand(self, card): 
    #     if card not in self.hand: 
    #         self.hand.append(card)
    
    # def remove_card_from_hand(self, card): 
    #     if card in self.hand: 
    #         self.hand.pop(card)

    # def take_turn(self, game_state, valid_moves): 
    #     self.strategy.chose_move(valid_moves)
        
    # # Does this need to happen at the game level? 
    # def discard(self, card, destination): 
    #     """Discards a card from the player's hand into a chose pile, taking in the card object and name of the destination pile"""
    #     discard_card = card
    #     valid_card = None
    #     for hand in self.__hands: 
    #         if card in hand:
    #             valid_card = True
    #             hand.pop(card)
    #             break
    #     if not valid_card: raise ERROR


    # def skip(): 
    #     continue

    # def draw(self, destination): 
    #     drawn_card = Pile.Deck.deal_card()
    #     destination

    # def play(self, card): 
    #     # How do I reference to the source and destination in the call in a way that I can call from in the player class
    #     self.game.play(card, self.__hand, )

    # def steal(self, source): 

    # def swap(self, source, card_to_remove): 

    # def see_card(self, card:object=Card): 
    #     """Adds input card into the seen_card list, even if it's been seen before""" 
    #     self.__seen_cards.append(card)
    def print_hand(self): 
        for pile in self._round_piles: 
            print(str(pile))


    def __str__(self): 
        return self.player_number

