import Card
import random
# import ABC

# Error classes that make it a bit nicer to read all the errors I'm reading. 
class IllegalCardError(ValueError): 
    pass

class EmptyPileError(IndexError):
    pass


class Pile:
    def __init__(self, visible=False, name=None, behaviour_on_empty=None):
        self._card_list = []
        self.visible = visible
        self.name = name
        self.behaviour_on_empty = behaviour_on_empty

    def add_card(self, card):
        """Appends a Card object to the pile."""
        if isinstance(card, Card.Card):
            self._card_list.append(card)
        else:
            raise IllegalCardError(f"Expected a Card object, got {type(card).__name__}.")

    def draw_card(self, card=None):
        """Pops and returns the specified card, or the top card if none is given."""
        if len(self._card_list) == 0:
            raise EmptyPileError(f"Cannot draw from empty pile: {self.name}")

        if card is None:
            return self._card_list.pop(0)

        if isinstance(card, Card.Card):
            if card in self._card_list:
                self._card_list.remove(card)
                return card
            raise IllegalCardError(f"Card {card} is not in pile: {self.name}")

        raise IllegalCardError(f"Expected a Card object, got {type(card).__name__}.")

    def shuffle(self):
        """Shuffles the pile in place."""
        random.shuffle(self._card_list)
        return self._card_list

    def return_pile(self):
        """Returns a shallow copy of the cards if visible, otherwise None."""
        if self.visible:
            return self._card_list.copy()
        return None

    def return_pile_sorted_by_attribute(self, attribute):
        """Returns a new list of cards sorted by the given attribute, or None if hidden."""
        if not self.visible:
            return None
        return sorted(self._card_list, key=lambda c: getattr(c, attribute))

    def __setitem__(self, index, card):
        if not isinstance(card, Card.Card):
            raise IllegalCardError(f"Expected a Card object, got {type(card).__name__}.")
        self._card_list[index] = card

    def __getitem__(self, index):
        return self._card_list[index]

    def __delitem__(self, index):
        del self._card_list[index]

    def __contains__(self, card):
        return card in self._card_list

    def __len__(self):
        return len(self._card_list)

    def __str__(self):
        if self.visible:
            return " ".join(str(card) for card in self._card_list)
        return f"Cards hidden - the pile contains {len(self._card_list)} cards"


class Deck:
    """Immutable blueprint of legal cards used to populate game piles."""

    def __init__(self, card_array, visible=True):
        self._cards = tuple(Card.Card(c[0], c[1]) for c in card_array)
        self.visible = visible

    def populate_from_deck(self):
        """Returns a shuffled list of cards from this deck without affecting the immutability of the base deck."""
        cards = list(self._cards)
        random.shuffle(cards)
        return cards

    def __len__(self):
        return len(self._cards)

    def __iter__(self):
        return iter(self._cards)

    def __str__(self):
        if self.visible:
            return " ".join(str(card) for card in self._cards)
        return f"Deck contains {len(self._cards)} cards"