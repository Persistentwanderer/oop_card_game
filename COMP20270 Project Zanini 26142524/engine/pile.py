import Card
# import ABC

class Pile():
    def __init__(self, behaviour_on_empty=None):
        self._card_list = []
        if isinstanc(behaviour_on_empty, dict): 
            self.behaviour_on_empty = behaviour_on_empty

    # def deal_card(self, destination): 
    #     # check the instance / class of the source and the destination
    #     card_to_deal = self.__card_list[0]
    #     self.__card_list.pop[0]
    #     return card_to_deal
        
    def add_card_to_pile(self, card): 
        """Appends the card object to the pile's card list"""
        self._card_list.append(card)

    def highest_card_in_pile(self, ranking_criteria):
        card_comparison_list = []
        for card in self._card_list: 
            card_comparison_list += card

    def shuffle(self):
        """Shuffles the pile"""
        random.shuffle(self.__card_list)
        return

    def return_pile(self): 
        """Returns a copy of the card list array."""
        if self._visibility == 1: 
            return self.__card_list.copy()
        else: return None
    
    def return_pile_sorted_by_attribute(self, attribute): 
        self.__pile_sorted_by_attribute = []
        for c in self.__card_list: 
            self.__pile_sorted_by_attribute.add(c.get_attributes())

        return sorted(self.__deck_sorted_by_attribute, key=lambda x: x[attribute])
        # reverse the string to make it so that the suit is the first thing that is ranked

    # Needs to be corrected for the allowing modification? 


    def __setitem__(self, card, player=None):
        self.__card_list.append({card: player})

    def __getitem__(self,card): 
        return self._card_list[card]

    def __delitem__(self, card): 
        self.__card_list.pop(card)

    def __lt__(self, other): 
        if isinstance(other, int): 
            return len(self._card_list) > other

    def __str__(self): 
        if self.visible == True: 
            output = ""
            for card in self._card_list: 
                output+=str(card)+" "
            return output
        else: return None

class PlayPile(Pile):
    def __init__(self, play_pile_card_list=None):
        super().__init__(self)
        # if clearable: self.clearable = clearable
        if play_pile_card_list: 
            for card in play_pile_card_list: 
                self.add_card_to_pile(card)

    def clear(self): 
        self.card

# class Hand(Pile): 
#     def __init__(self):
#         super().__init__(self)
#         self.player = player

class Deck(Pile):
    def __init__(self, card_array, visibility):
        super().__init__(visibility)
        for c in card_array:
            c_value = c[0]
            c_suit = c[1]
            self._card_list.append(c_value, c_suit)
        self.visible = visibility

    def populate_pile(self, card_list=None):
        card_array = dict()
        if card_list:
            for card in card_list: 
                Card.Card(card[0], card[1])
        else: 
            for card in self._card_list:
                Card.Card(card[0], card[1])
        return card_array

    def add_card_to_pile(): 
        pass
    
    def __setitem__(): 
        return ValueError("Cannot add a card to the main deck after init")
    def __delitem__(): 
        return ValueError("Cannot remove a card to the main deck after init")
class IllegalCardError(ValueError): 
    pass