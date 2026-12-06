import Card
import random
import copy
# import ABC

class Pile():
    def __init__(self, visible=False, name=None):
        self._card_list = []
        self.visible = visible
        self.name = name

    def add_card(self, card): 
        """Appends the card object to the pile's card list"""
        if isinstance(card, Card.Card): 
            self._card_list.extend(card)
        else: 
            raise IllegalCardError()

    def draw_card(self, card=None): 
        """Pops the card input into it and returns the popped card. If not provided a card object, it will return the first element of the pile."""
        if not card: 
            drawn_card = self._card_list[0]
            self._card_list[pile_name][0].pop()
            return drawn_card
        
        if isinstance(card, Card.Card): 
            if card in self._card_list[pile_name]: 
                self._card_list[pile_name].pop(card)
                return card
            else: raise IllegalCardError(f"Your card {card} exists, but not in this pile: {self.name}")
        else: raise IllegalCardError(f"You tried to enter the non-card object {card} into a deck.")

    # def highest_card_in_pile(self, ranking_criteria):
    #     card_comparison_list = []
    #     for card in self._card_list: 
    #         card_comparison_list += card

    def shuffle(self):
        """Shuffles the pile"""
        random.shuffle(self._card_list)
        return self._card_list

    def return_pile(self): 
        """Returns a copy of the card list array."""
        if self.visible: 
            return_pile = copy.deepcopy(self._card_list)
            return return_pile
        else: return "The pile is not visible"
    
    def return_pile_sorted_by_attribute(self, attribute): 
        """Returns a deep copy of the elements sorted by the input attribute"""
        if self.visible:
            pile_sorted_by_attribute = []
            for c in self._card_list: 
                pile_sorted_by_attribute.add(c.get_attributes())
            copy.deepcopy(sorted(pile_sorted_by_attribute, key=lambda x: x[attribute]))
            return pile_sorted_by_attribute
        else: return f"The pile {self.name} is not visible to you"
        # reverse the string to make it so that the suit is the first thing that is ranked

    def __setitem__(self, card, player=None):
        self._card_list.append(card)

    def __getitem__(self,card): 
        return self._card_list[card]

    def __delitem__(self, card): 
        self._card_list.pop(card)

    # def __lt__(self, other): 
    #     if isinstance(other, int): 
    #         return len(self._card_list) < other

    # def __gt__(self, other): 
    #     if isinstance(other, int): 
    #         return len(self._card_list) > other

    # def __eq__(self, other): 
    #     if isinstance(other, int): 
    #         return len(self._card_list) == other
    
    def __len__(self): 
        return len(self._card_list)

    def __str__(self): 
        if self.visible: 
            output = ""
            for card in self._card_list: 
                output+=str(card)+" "
            return output
        else: return f"Cards hidden - the pile contains {len(self._card_list)} cards"

class Deck(Pile):
    def __init__(self, card_array, visible=True):
        super().__init__(True, None)
        for c in card_array:
            c_value, c_suit = c[0], c[1]
            self._card_list.append(Card.Card(c_value,c_suit))
        self.visible = visible

    def populate_from_deck(self): 
        """Populates a pile with all cards from the deck"""
        newpile = copy.deepcopy(self._card_list)
        random.shuffle(newpile)
        return newpile

    def return_deck(): 

    def add_card(): 
        pass
    
    def draw_card(): 
        pass

    def __setitem__(): 
        raise ValueError("Cannot add a card to the main deck after init")
    def __delitem__(): 
        raise ValueError("Cannot remove a card to the main deck after init")

class IllegalCardError(ValueError): 
    return (f"You tried to add a card to the deck {self.name} that wasn't properly formed as a Card.Card object.")