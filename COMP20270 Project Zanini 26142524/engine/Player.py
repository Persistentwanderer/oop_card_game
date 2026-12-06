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
        
    @property
    def strategy(self): 
        return self.strategy

    def set_strategy(self, strategy): 
        # print(strategy)
        if strategy.lower() == "random": 
            self.strategy = Strategy.Random()
        # if strategy.lower() == "greedy": 
        #     self._strategy = Strategy.Greedy()
        # if strategy.lower() == "tactical": 
        #     self._strategy = Strategy.tactical()

        return self.strategy

    def __contains__(self, pile_name): 
        return pile_name in self._round_piles

    def add_round_pile(self, pile_name, visible=False): 
        self._round_piles.update({pile_name: Pile.Pile(visible)})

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


    def print_hand(self): 
        for pile in self._round_piles: 
            print(str(pile.items()))


    def __str__(self): 
        return str(self.player_number)

