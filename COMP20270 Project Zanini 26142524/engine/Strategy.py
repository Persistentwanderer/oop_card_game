import random
from abc import ABC, abstractmethod

class Strategy(ABC): 
    """Base Strategy class to meet some OOP brownie points""" 

    @abstractmethod
    def choose_move(self, valid_moves, game_state=None):
        pass

    @abstractmethod
    def choose_card(self, source, game_state=None):
        pass
    
    # Helpers that poll the game_state
    def _card_rank(self, card, ranking):
        if ranking and card.value in ranking:
            return ranking.index(card.value)
        return card.value

    def _get_playable_cards(self, source, game_state):
        """Returns cards from source that are legal to play on top of play_pile."""
        ## Would need lots of changes to implement something like irish 45
        cards = [source[i] for i in range(len(source))]
        if not game_state:
            return cards

        play_pile = game_state.get("play_pile")
        ranking = game_state.get("ranking") or []
        beat_mode = game_state.get("beat_previous_by", "any")

        if not play_pile or len(play_pile) == 0 or beat_mode == "any":
            return cards

        top_rank = self._card_rank(play_pile[-1], ranking)
        playable = []
        for card in cards:
            rank = self._card_rank(card, ranking)
            if beat_mode == "equal_or_higher" and rank >= top_rank:
                playable.append(card)
            elif beat_mode == "higher" and rank > top_rank:
                playable.append(card)
            elif beat_mode == "equal_or_lower" and rank <= top_rank:
                playable.append(card)
            elif beat_mode == "lower" and rank < top_rank:
                playable.append(card)

        return playable

# class GreedyStrategy(Strategy): 
#     def __init__(self, player, motivation): 
#         super().__init__()
#         self.__motivation = motivation

class Random(Strategy): 
    """Selects any valid move at random"""
    def __init__(self): 
        super().__init__()

    def choose_move(self, valid_moves, game_state=None): 
        skip_move = next((m for m in valid_moves if m.get("action_type") == "skip"), None)
        hand = game_state.get("hand") if game_state else None

        # Forced pass if nothing in hand can beat the pile
        # They used to just cheat
        if hand is not None and skip_move and not self._get_playable_cards(hand, game_state):
            return skip_move

        return random.choice(valid_moves)

    def choose_card(self, source, game_state=None): 
        playable = self._get_playable_cards(source, game_state)
        if playable:
            return random.choice(playable)
        return random.choice([source[i] for i in range(len(source))])

class Greedy(Strategy):
    """Aggressive strategy, always plays the highest-rank card it can."""

    def choose_move(self, valid_moves, game_state=None):
        play_move = next((m for m in valid_moves if m.get("action_type") != "skip"), valid_moves[0])
        skip_move = next((m for m in valid_moves if m.get("action_type") == "skip"), None)
        hand = game_state.get("hand") if game_state else None

        if hand is not None and skip_move and not self._get_playable_cards(hand, game_state):
            return skip_move

        return play_move

    def choose_card(self, source, game_state=None):
        ranking = game_state.get("ranking", []) if game_state else []
        playable = self._get_playable_cards(source, game_state) or [source[i] for i in range(len(source))]
        return max(playable, key=lambda c: self._card_rank(c, ranking))

class Tactical(Strategy):
    """For president only :( Dumps lowest playable card first and tries to save 2s for later.""" 
    def choose_move(self, valid_moves, game_state=None):
        play_move = next((m for m in valid_moves if m.get("action_type") != "skip"), valid_moves[0])
        skip_move = next((m for m in valid_moves if m.get("action_type") == "skip"), None)

        if not game_state or not skip_move:
            return play_move

        hand = game_state.get("hand")
        if hand is None:
            return play_move

        playable = self._get_playable_cards(hand, game_state)
        if not playable:
            return skip_move

        # If I had more time I'd track all played cards to count remaining 2s/aces,
        # for now just hold onto the top ranked card while the player still have > 3 cards left
        ranking = game_state.get("ranking") or []
        play_pile = game_state.get("play_pile")
        if ranking and play_pile and len(play_pile) > 0 and len(hand) > 3:
            top_rank = len(ranking) - 1
            if min(self._card_rank(c, ranking) for c in playable) == top_rank:
                return skip_move

        return play_move

    def choose_card(self, source, game_state=None):
        ranking = game_state.get("ranking", []) if game_state else []
        playable = self._get_playable_cards(source, game_state) or [source[i] for i in range(len(source))]
        return min(playable, key=lambda c: self._card_rank(c, ranking))