import operator
import Pile
import Player
import GameConfig


class Game:
    """Runs the game selected by the GamePicker, taking in players and strategies."""

    def __init__(self, game_file, players, number_of_cpu=0, *args):
        self.operators = {"equals": operator.eq,"matches": operator.eq,"greater_than": operator.gt, "less_than": operator.lt}

        # Hallelujah no more massive __init__ 
        self.config = GameConfig.GameConfig(game_file)
        self.deck = self.config.deck

        self._round_piles = {}
        self.trump_suit = None
        self.player_ranks = {}

        # Initialises the players and passes through their strategies
        self._players = []
        self.set_players(players)

        if self.config.dealer_enabled:
            self.set_dealer()


    def players(self):
        return self._players

    def set_players(self, players):
        # Already defined in GamePicker
        if len(players) not in self.config.valid_player_counts:
            raise ValueError("You have entered an invalid amount of players")

        # Initialises a player object for each tuple in player
        self._players = [Player.Player(*p) for p in players]
        return self._players

    def set_dealer(self):
        """Initialises either a fixed or a rotating dealer from the yaml file provided."""
        self.dealer_index = None
    
        # Two options - rotating and house dealer 
        if self.config.dealer_rotates:
            # Sets the stater player to be the dealer for the first round
            self.dealer_index = 0
            self.dealer = self._players[self.dealer_index]
        else:
            # Fixed house dealer
            self.dealer = Player.Dealer(
                strategy=self.config.dealer_strategy,
                is_player=self.config.dealer_player,
                rotates=False,
            )
            if self.dealer.is_player:
                self._players.append(self.dealer)

        return self.dealer

    def rotate_dealer(self):
        """Moves the dealer role to the next player as defined in the turn order."""
        ## Need to implement a way to set the turn order differently either clockwise or something like with uno / president where a player can cut in. 

        # Validates that we have a rotating dealer and players, not strictly necessary
        if self.config.dealer_rotates and self._players:
            # Increments the player index using modulo to keep it within the range - again this should probably be done differently
            self.dealer_index = (self.dealer_index + 1) % len(self._players)
            self.dealer = self._players[self.dealer_index]

    def check_round_end_conditions(self, timing, context=None):
        """Runs through the end conditions depending on when they trigger, and calls a separate check for each."""

        # Runs through all conditions
        for condition in self.config.round_end_conditions:
            # Cancels out conditions that don't match the game state timing 
            if condition.get("timing") != timing:
                continue

            condition_type = condition.get("condition_type")

            if condition_type == "pile_size":
                if self._check_pile_size(condition):
                    return True

            elif condition_type == "max_turns":
                # Avoiding infinite loops
                if self.turn_count >= condition.get("amount", 1000):
                    self.hit_turn_cap = True
                    return True

            # Working on implementing other conditions
            # elif condition_type == "card_played":
            #     if self._check_card_played(condition, context):
            #         return True
            # elif condition_type == "card_combination_played": 

        return False


    def _check_pile_size(self, condition):
        """Polls the target pile or list of piles, and tests their length against the rule established in the game rules."""

        # Fetches the pile and pile objects from the YAML as one object or a tuple
        pile_names = condition.get("piles") or [condition.get("pile")]
        owner = condition.get("owner", "table")
        op_name = condition.get("operator")
        amount = condition.get("amount")

        # fetches the operator function from the dictionary to avoid a long long if loop
        op_func = self.operators.get(op_name)
        if not op_func:
            raise ValueError(f"Unsupported operator: {op_name}")

        # Still need to implement more complex logic here
        # Returns the piles that match the conditions and their totals
        if owner == "table":
            piles = [self.lookup_piles(name) for name in pile_names]
            totals = [sum(len(p) for p in piles if p is not None)]
        else:
    
            totals = []
            for player in self._players:
                piles = [self.lookup_piles(name, player) for name in pile_names]
                totals.append(sum(len(p) for p in piles if p is not None))
        
        # Checks the sum of the piles included against the amount specified in the game conditions
        results = [op_func(total, amount) for total in totals]
        if not results:
            return False

        if owner == "all_players":
            return all(results)
        return any(results)


    def pre_round_config(self):
        """Configures new piles for every round and runs pre_round actions"""

        # Runs every round - there are some games where cards can get conserved round to round... no time
        self._round_piles = {}
        # Resets round piles for players
        for player in self._players:
            player.reset_round_piles()
        
        # Reset trump suit every round; if the game uses a fixed trump suit (like Spades or Tarot), set it straight from YAML
        self.trump_suit = None
        if self.config.trumps_enabled and self.config.trump_suit in self.config.legal_suits:
            self.trump_suit = self.config.trump_suit

        # Runs through all the actions in the pre_round_actions
        for action in self.config.pre_round_actions:
            action_type = action.get("action_type")

            # Sets game piles
            # I've learned a new way to do this with a dict but I truly cannot right now
            if action_type == "generate_piles":
                for pile in action.get("piles") or action.get("pile", []):
                    if pile.get("player_pile"):
                        # Sets player piles
                        for player in self._players:
                            player.add_round_pile(
                                pile.get("name"),
                                pile.get("visible", False),
                                pile.get("behaviour_on_empty"),
                            )
                    else:
                        # Sets global piles
                        self.set_round_pile(
                            pile.get("name"),
                            pile.get("visible", False),
                            behaviour_on_empty=pile.get("behaviour_on_empty"),
                        )

            # Card exchange action for president pre-round action
            elif action_type == "card_exchange":
                self.handle_card_exchange(action)
            # Populates cards from deck - unique action to maintain the immutability of the deck, though perhaps not fully necessary
            elif action_type == "populate_from_deck":
                destination = self.lookup_piles(action.get("destination"))
                cards_to_add = self.deck.populate_from_deck()
                for card in cards_to_add:
                    destination.add_card(card)

            elif action_type == "distribute_cards":
                self.translate_distribute_cards(action)

            # Was not able to get the trump fully implemented in the time I had. 
            elif action_type == "set_trump":
                source_pile = self.lookup_piles(action.get("source"))
                if source_pile is not None and len(source_pile) > 0:
                    self.trump_suit = source_pile[-1].suit

        # # if I had time I would check the build conditions and have a modular builder that would either populate 
        # self.drawpile = Pile.DrawPile(drawpile_cardlist, False)
        # self.drawpile.shuffle()

        # # Need to add some code that checks if the playpile comes pre-populated etc
        # self.playpile = Pile.PlayPile()

    def get_round_summary(self, verbose=True):
        """Tallies card count, determines the round winner and information for the notebook"""

        totals = {}
        for player in self._players:
            piles = player.get_all_piles()
            totals[player] = sum(len(p) for p in piles.values())

        # Rudimentary way to get around evaluating win conditions
        # need to implement yet another dict to check 
        # Rank players from best to worst for multi-round games like President
        reverse_sort = self.config.round_win_by != "fewest_cards"
        ranked = sorted(self._players, key=lambda p: totals[p], reverse=reverse_sort)
        self.player_ranks = {
            "President": ranked[0],
            "Trou": ranked[-1],
        }
        if len(ranked) >= 4:
            # Hard-coding the player ranks cause I've had enough of .get for a few days
            self.player_ranks["Vice-President"] = ranked[1]
            self.player_ranks["Vice-Trou"] = ranked[-2]

        # Determining winner logic - still need to determine a ranking system which I could be able to take into the game state or pre_round_actions for president card distribution
        target_score = totals[ranked[0]]
        winners = [p for p, count in totals.items() if count == target_score]
        winner = winners[0] if len(winners) == 1 else None

        # Logging for the Jupyter notebook curtesy of AI 
        if verbose:
            print(f"\n{self.config.name} ended after {self.turn_count} turns")
            for name, pile in self._round_piles.items():
                print(f"  {name}: {len(pile)}")
            for player in self._players:
                piles = player.get_all_piles()
                pile_counts = ", ".join(f"{name}: {len(p)}" for name, p in piles.items())
                print(f"  Player {player} ({type(player.strategy).__name__}) -> {pile_counts} (total: {totals[player]})")
            if winner:
                print(f"Winner: Player {winner} ({type(winner.strategy).__name__})")
            else:
                print("Game ended in a tie.")

        # Results for analysis and graphing curtesy of AI
        result = {
            "game": self.config.name,
            "turns": self.turn_count,
            "winner_id": winner.player_number if winner else None,
            "winning_strategy": type(winner.strategy).__name__ if winner else "Tie",
            "hit_turn_cap": self.hit_turn_cap,
            "total_passes": self.total_passes,
            "total_ties": self.total_ties,
        }
        for player in self._players:
            result[f"p{player.player_number}_strategy"] = type(player.strategy).__name__
            result[f"p{player.player_number}_cards"] = totals[player]

        return result        

    def player_pile_exists(self, pile_name):
        """Checks that a player pile exists and returns a bool"""
        for player in self._players:
            if pile_name in player:
                return True
        return False

    def new_game_session(self, verbose=True):
        """Starts a new game session with the players established in the YAML file."""
        self._round_piles = {}
        self.pre_round_config()
        # Returns the results for logging
        return self.play_round(verbose=verbose)

    def play_round(self, verbose=True):
        """Runs through the round_flow until an end condition is met."""
        self.cards_played = []
        self.turn_count = 0
        self.hit_turn_cap = False
        self.total_passes = 0
        self.total_ties = 0
        self.round_winner = None
        # Still need to hook up multi-layered winner rankings later
        self.round_loser = None
        
        # Tracks how many times players have passed (ie. no higher cards) to make sure that if all players pass, the player who last played wins
        consecutive_passes = 0
        players_to_skip = 0
        round_active = True

        while round_active:
            self.turn_count += 1
            # Once again I've learned how to do this better but I am not going back in there
            # Runs through all the actions in the round flow
            for action in self.config.round_flow:
                action_type = action.get("action_type")

                if action_type == "play":
                    for player in self._players:
                        # Skip this player if the previous play triggered a skip effect
                        if players_to_skip > 0:
                            players_to_skip -= 1
                            # Conflicts with the consecutive pass logic so have to decrement it back down.
                            consecutive_passes += 1
                            if consecutive_passes >= len(self._players) - 1:
                                play_pile = self._round_piles.get("play_pile")
                                discard_pile = self._round_piles.get("discard_pile")
                                if play_pile is not None and discard_pile is not None and len(play_pile) > 0:
                                    self.distribute_cards(play_pile, discard_pile, len(play_pile))
                                consecutive_passes = 0
                            continue

                        valid_moves = action.get("valid_moves")
                        game_state = self.build_game_state(player, valid_moves)
                        played_move = self.take_move(player, valid_moves, game_state)

                        if played_move.get("action_type") == "distribute_cards":
                            play_pile = self._round_piles.get("play_pile")
                            prev_top = play_pile[-1] if play_pile and len(play_pile) > 0 else None
                            moved = self.translate_distribute_cards(played_move, active_player=player, game_state=game_state)
                            consecutive_passes = 0

                            # Check if matching the previous card triggers skip_next_player_turn
                            if prev_top is not None and moved and moved[-1].value == prev_top.value:
                                for effect in self.config.card_effects:
                                    if isinstance(effect, dict) and effect.get("trigger") == "match_previous_rank" and effect.get("type") == "skip_next_player_turn":
                                        players_to_skip += (effect.get("params") or {}).get("number_of_players_to_skip", 1)

                            if self.check_round_end_conditions("on_play", context={"player": player, "cards": moved}):
                                round_active = False
                                break

                        elif played_move.get("action_type") == "skip":
                            self.total_passes += 1
                            consecutive_passes += 1
                            # Everyone else passed, so clear the table pile to start fresh
                            if consecutive_passes >= len(self._players) - 1:
                                play_pile = self._round_piles.get("play_pile")
                                discard_pile = self._round_piles.get("discard_pile")
                                if play_pile is not None and discard_pile is not None and len(play_pile) > 0:
                                    self.distribute_cards(play_pile, discard_pile, len(play_pile))
                                consecutive_passes = 0

                    if not round_active:
                        break

                elif action_type == "eval":
                    self.evaluate_turn(action)

                elif action_type == "distribute_cards":
                    self.translate_distribute_cards(action)

            # Check end-of-turn conditions (like empty piles or max turns)
            if round_active and self.check_round_end_conditions("end_of_turn"):
                round_active = False

        return self.get_round_summary(verbose=verbose)    

    def take_move(self, player, valid_moves, game_state=None):
        """Gets the player strategy to choose a move out of the valid moves it could take""" 
        return player.choose_move(valid_moves, game_state)

    def build_game_state(self, player, valid_moves):
        # Give the source pile from the first play move to strategies for inspection of the player's hand
        play_move = next((m for m in valid_moves if m.get("action_type") != "skip"), None)
        hand = None
        if play_move and self.player_pile_exists(play_move.get("source")):
            hand = self.lookup_piles(play_move.get("source"), player)

        return {
            "hand": hand,
            "play_pile": self._round_piles.get("play_pile"),
            "ranking": self.config.base_value_ranking,
            "beat_previous_by": self.config.beat_previous_by,
            "trump_suit": self.trump_suit,
        }
    def print_round_summary(self):
        """Visualises the round summary before I confront the horrors of matlab"""
        print(f"\n{self.config.name} ended after {self.turn_count} turns")
        print("Piles at end of game:")
        for name, pile in self._round_piles.items():
            print(f"  {name}: {len(pile)}")

        totals = {}

        for player in self._players:
            piles = player.get_all_piles()
            pile_counts = ", ".join(f"{name}: {len(p)}" for name, p in piles.items())
            total = sum(len(p) for p in piles.values())
            totals[player] = total
            print(f"  Player {player} ({type(player.strategy).__name__}) -> {pile_counts} (total: {total})")

        highest = max(totals.values())
        winners = [p for p, count in totals.items() if count == highest]

        if len(winners) == 1:
            print(f"Winner: Player {winners[0]} with {highest} cards")
            return winners[0]

        print("Game ended in a tie.")
        return None

    def handle_empty_pile(self, pile, active_player=None):
        """Checks a pile's behaviour_on_empty when it hits 0 cards."""
        # So far, it's a "refill_empty_pile", but I had ambitions before I started this game
        behaviour = pile.behaviour_on_empty
        if not behaviour:
            return

        if behaviour.get("action") == "refill_from":
            refill_pile_name = behaviour.get("source")
            if active_player and self.player_pile_exists(refill_pile_name):
                refill_source = self.lookup_piles(refill_pile_name, active_player)
            else:
                refill_source = self.lookup_piles(refill_pile_name)

            if refill_source is not None and len(refill_source) > 0:
                self.distribute_cards(refill_source, pile, len(refill_source))
                if behaviour.get("shuffle", False):
                    pile.shuffle()

    def handle_card_exchange(self, action):
        """Swaps cards between ranked players for President at the start of a new round."""
        # Skipping any round where players don't have ranks
        if not self.player_ranks:
            return

        pile_name = action.get("pile", "hand")
        planned_swaps = []

        # Stage all swaps first so a player doesn't accidentally hand back a card they just received
        for rule in action.get("exchange_rules", []):
            giver = self.player_ranks.get(rule.get("from"))
            receiver = self.player_ranks.get(rule.get("to"))
            if not giver or not receiver or giver == receiver:
                continue

            giver_hand = self.lookup_piles(pile_name, giver)
            receiver_hand = self.lookup_piles(pile_name, receiver)
            if not giver_hand or not receiver_hand:
                continue

            count = rule.get("count", 1)
            # "best" takes highest-ranked cards; "worst" / "any" dumps lowest-ranked cards
            take_highest = rule.get("type", "best") == "best"
            cards = [giver_hand[i] for i in range(len(giver_hand))]
            cards.sort(key=lambda c: self.score_card(c, "value"), reverse=take_highest)

            planned_swaps.append((giver_hand, receiver_hand, cards[:count]))

        for giver_hand, receiver_hand, cards_to_give in planned_swaps:
            self.distribute_cards(giver_hand, receiver_hand, cards_to_give)

    def translate_distribute_cards(self, action, active_player=None, game_state=None):
        """Takes a dictionary from an action and translates it into distribute cards commands"""

        source_name = action.get("source")
        destination_name = action.get("destination")
        cards = action.get("cards_to_distribute", 1)
        quantum = action.get("quantum") or 1

        # Find the source pile and make sure it exists
        if active_player and self.player_pile_exists(source_name):
            source = self.lookup_piles(source_name, active_player)
        else:
            source = self.lookup_piles(source_name)

        # Check if the pile refills from another pile (e.g. discard pile)
        if len(source) == 0 and source.behaviour_on_empty:
            self.handle_empty_pile(source, active_player)

        if len(source) == 0:
            return []

        if cards == "all":
            cards = len(source)

        players_to_distribute_to = action.get("players_to_distribute_to")

        # Implement checking for how to distribute cards to players
        if players_to_distribute_to == "all":
            player_piles = [self.lookup_piles(destination_name, p) for p in self._players]
            # Keeps track of movements executed during the turn
            cards_moved = []
            # 
            if action.get("cards_to_distribute") in (None, "all"):
                while len(source) > 0:
                    for player_pile in player_piles:
                        if len(source) == 0:
                            break
                        moved = self.distribute_cards(source, player_pile, min(quantum, len(source)))
                        cards_moved.extend(moved)
            else:
                
                remaining = cards
                while remaining > 0 and len(source) > 0:
                    deal_now = min(quantum, remaining)
                    for player_pile in player_piles:
                        if len(source) == 0:
                            break
                        moved = self.distribute_cards(source, player_pile, min(deal_now, len(source)))
                        cards_moved.extend(moved)
                    remaining -= deal_now
            return cards_moved 

        elif players_to_distribute_to:
            # Looks up player attributes on Game like round_winner or round_loser
            target_player = getattr(self, players_to_distribute_to, None)
            if not isinstance(target_player, Player.Player):
                return []
            destination = self.lookup_piles(destination_name, target_player)

        else:
            if active_player and self.player_pile_exists(destination_name):
                destination = self.lookup_piles(destination_name, active_player)
            else:
                destination = self.lookup_piles(destination_name)
            
        # Checks if it's a drawpile where all cards are hidden, or if it's a pile where strategy might come into play and runs a the strategy choice
        if action.get("choose_card") and active_player and cards == 1:
            chosen = active_player.choose_card(source, game_state)
            return self.distribute_cards(source, destination, [chosen])

        return self.distribute_cards(source, destination, cards)

    def evaluate_turn(self, action):
        """Compares (player, card) pairs in self.cards_played using the ranking established in the game YAML."""
        if not self.cards_played:
            self.round_winner = None
            return

        criteria = action.get("ranking_criteria", "value")
        scored_plays = []

        for player, card in self.cards_played:
            score = self.score_card(card, criteria)
            scored_plays.append((score, player, card))

        # Haven't implemented lowest_score logic yet
        highest_score = max(score for score, _, _ in scored_plays)
        # lowest_score = min(score for score, _, _ in scored_plays)
        winners = [player for score, player, _ in scored_plays if score == highest_score]

        if len(winners) == 1:
            self.round_winner = winners[0]
        else:
            # Old logic from Bataille, will not have the time to look into what I need to do to make the player rankings for president
            self.round_winner = None  # Tie: cards stay in play_pile for bataille 
            self.total_ties += 1

        self.cards_played = []

    def score_card(self, card, criteria):
        """Returns a comparable rank score based on YAML base_value_ranking / base_suit_ranking."""
        
        # Still need to implement variable scoring
        if criteria == "value":
            score = (self.config.base_value_ranking.index(card.value),)
        elif criteria == "suit" and self.config.base_suit_ranking:
            score = (self.config.base_suit_ranking.index(card.suit),)
        elif isinstance(criteria, list):
            scores = []
            for attr in criteria:
                if attr == "value" and self.config.base_value_ranking:
                    scores.append(self.config.base_value_ranking.index(card.value))
                elif attr == "suit" and self.config.base_suit_ranking:
                    scores.append(self.config.base_suit_ranking.index(card.suit))
            score = tuple(scores)
        else:
            raise ValueError(f"Unsupported ranking criteria: {criteria}")

        # Implementing tentative logic to get trumps to work
        if self.config.trumps_enabled and self.trump_suit is not None:
            # Prepends 1 for trumps vs 0 for off-suits so trumps beat all other suits
            is_trump = 1 if card.suit == self.trump_suit else 0
            return (is_trump,) + score

        return score

    def track_plays(self, player, moved_cards):
        """Does what it says on the tin - adds the player and card to cards_played"""
        for card in moved_cards:
            self.cards_played.append((player, card))

    def lookup_piles(self, pile_name, player=None):
        """Returns the pile object from self._round_piles, or from the player if a Player object is passed in."""
        if not player:
            if pile_name in self._round_piles:
                return self._round_piles.get(pile_name)
            elif self.player_pile_exists(pile_name):
                raise ValueError("You referred to a player pile without specifying which player you wanted to play.")
            else:
                raise ValueError("You looked up a pile that hasn't been initialised yet.")

        elif isinstance(player, Player.Player):
            if pile_name in player:
                return player.get_pile(pile_name)
        elif isinstance(player, list):
            raise NotImplementedError("You're gonna have to go through this function player by player instead of trying to pass in a list.")

    def set_round_pile(self, pile_name, visible, behaviour_on_empty=None):
        if isinstance(pile_name, str):
            if pile_name not in self._round_piles:
                self._round_piles[pile_name] = Pile.Pile(visible, pile_name, behaviour_on_empty)
            else:
                raise NotImplementedError("A pile already exists for that name.")
        else:
            raise ValueError("Your pile name wasn't a valid string")

    def distribute_cards(self, source, destination, card_input=None):
        """Takes in a source pile, destination pile, and either a list of cards or an int to move from source to destination."""
        cards_moved = []
        if isinstance(card_input, list):
            if isinstance(source, Pile.Pile) and isinstance(destination, Pile.Pile):
                for c in card_input:
                    if c in source:
                        card_drawn = self.distribute_card(source, destination, c)
                        cards_moved.append(card_drawn)
                    else:
                        raise ValueError(f"Input list card_input contained cards that did not belong to its source {source}")

        elif isinstance(card_input, int):
            for _ in range(card_input):
                if len(source) == 0:
                    break
                card_drawn = self.distribute_card(source, destination)
                cards_moved.append(card_drawn)

        else:
            raise ValueError("Your cards input was not a list or an int.")

        return cards_moved

    def distribute_card(self, source, destination, card=None):
        if not isinstance(source, Pile.Pile) or not isinstance(destination, Pile.Pile):
            raise ValueError("Source and destination must be Pile objects.")

        card_drawn = source.draw_card(card)
        destination.add_card(card_drawn)
        return card_drawn