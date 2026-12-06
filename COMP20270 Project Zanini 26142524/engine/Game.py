import os
import copy
import json 
import yaml
# Apparently allows you to not have to define loader and dumper each time you call to YAML
try:
    from yaml import CLoader as Loader, CDumper as Dumper
except ImportError:
    from yaml import Loader, Dumper
import Card
import Pile
import Player

class Game(): 
    """Runs a game off of a YAML game file, with a dictionary containing player details"""
    def __init__(self, game_file, players, number_of_cpu, *args): 

        if game_file: 
            # Opens the game yaml file
            with open(str(game_file), "r", encoding="utf-8") as f:
                self._game_yaml = yaml.full_load(f)
                # self.name = self._game_yaml.get("game_metadata").get("name")

                ### GAME CONFIG
                self._game_config = self._game_yaml.get("game_config")

                # Need to define valid strategy logic sometime
                # self._strategies = self._game_yaml("valid_strategies")
            
                ## Set player details
                self.valid_player_counts = self._game_yaml.get("player_config").get("valid_player_counts")
                self.set_players(players)

                ## Set dealer details if the game features a dealer
                dealer = self._game_yaml.get("dealer_config")
                if dealer.get("dealer_enabled"): 
                    import Dealer
                    self.set_dealer()

                ### Deck Config
                try: 
                    self.set_deck(self._game_yaml.get("deck_config"))
                except ValueError as error: 
                    print(error)

                ## Set base card rankings:
                card_config = self._game_yaml.get("card_config")
                self.base_value_ranking = card_config.get("base_value_ranking")
                self.base_suit_ranking = card_config.get("base_suit_ranking")

                # ## Set card effects
                # enabled_effects = card_config.get("card_effects")
                # self.card_triggers = {}
                # for trigger in card_config.get("effect_triggers"): 

                ### Play Rules 
                play_rules = self._game_yaml.get("play_rules")
                self.attribute_ranking_order = play_rules.get("attribute_ranking_order")

                ## This needs to be established as an actual check that'll get run
                # self.allowed_combinations = play_rules.get("allowed_combinations")
                
                # ### Match Setter
                # match_rules = self._game_yaml.get("session_config")

                ### Round setter 
                rounds_config = self._game_yaml.get("rounds_config")

                self.pre_round_actions = rounds_config.get("pre_round_actions")                

                self.pre_round_config()
                self.round_end_condition = rounds_config.get("round_end_condition")
                self.round_flow = rounds_config.get("round_flow")
                

                

    # Trying to figure out if it makes sense for the 
    def players(self): 
        return self._players
    
    def set_players(self, players): 
        # Already defined in the gamepicker # Check that player array is valid and within the player_range
        if len(players) not in self.valid_player_counts: 
            raise ValueError("You have entered an invalid amount of players")

        self._players = []
        for p in players: 
            self._players.append(Player.Player(p))

        return self._players

    # @property
    def deck(self, deck_config): 
        """Returns a deep copy of the original version of the deck for strategising"""
        return copy.deepcopy(self._deck)
    
    def set_deck(self, deck_config): 
        # Technically these don't need to be instance values, but leaving possibility of mutable deck
        self.legal_cards = deck_config.get("legal_cards")
        self.legal_values = self.legal_cards.get("values")
        self.legal_suits = self.legal_cards.get("suits")
        card_array = deck_config.get("card_array")
        illegal = self.check_for_illegal_cards(card_array)

        if not illegal: 
            self.deck = Pile.Deck(deck_config.get("card_array"), True)
        else: raise ValueError(f"Illegal Cards: {illegal}")
        return self.deck  

    def check_for_illegal_cards(self, card_list): 
        """Function that takes an input card_list, and returns a list of illegal cards if any, and None if all cards are legal.""" 
        illegal = []
        for card in card_list:
            if card[0] not in self.legal_values or card[1] not in self.legal_suits: 
                illegal.append(card)
        if illegal != []: return illegal
        else: return None

#### CAN BE INCLUDED IN ANOTHER EFFECT
    # def clear_pile(self, source=None, destination=None): 
    #     if isinstance(pile, Pile) and isinstance(destination, Pile): 
    #         # Code to transfer the cards from source to destination 
    #         ## TODO - implement a getter and setter 
    #         for card in source:
    #             destination.append(card)
    #             source.remove(card)
    #     # Is this the right kind of error?
    #     else: raise TypeError("You must include a valid source and destination for the clear_pile effect")
    def check_round_end_condition(self, pile=None): 
        """Takes a pile object and runs it against the parameters defined in the YAML file."""
        pile_meets_condition = self.round_end_condition.get("pile_meets_condition")
        if pile: 
            if pile_meets_condition:
                condition = pile_meets_condition.get("condition") 
                if condition == "matches": 
                    if len(pile) == pile_meets_condition["amount"]: 
                        return True
                if condition == "greater_than": 
                    if len(pile) > pile_meets_condition["amount"]: 
                        return True
                if condition == "less_than": 
                    if len(pile) < pile_meets_condition["amount"]: 
                        return True


    def pre_round_config(self): 
        self._round_piles = dict()
        # Series of checks on if the action to be taken 
        for action in self.pre_round_actions:
            if action.get("action_type") == "generate_piles":
                # if not action.get("source"):
                for pile in action.get("pile"):
                    # Separate logic for piles that need to be created for every single player. 
                    if pile.get("player_pile"): 
                        for player in self._players: 
                            player.add_round_pile(pile.get("name"), pile.get("visible"))
                    else: self.set_round_pile(pile.get("name"), pile.get("visible"))

            # Defining the calls for distribute action. 
            elif action.get("action_type") == "populate_from_deck": 
                destination = action.get("destination")
                if destination in self._round_piles: 
                    self._round_piles.get(destination).add_cards(self.deck.populate_from_deck())

            elif action.get("action_type") == "distribute": 
                # Locates the source pile
                source = self.lookup_piles(action["source"])
                cards = action.get("cards")
                if cards == "all": 
                    cards = len(source)
                

                # Locates the destination pile
                if action["players_to_distribute_to"]: 
                    player_piles = []
                    if action["players_to_distribute_to"] == "all": 
                        for player in self._players: 
                            player_piles += player[destination]
                        self.distribute_cards(source, player_piles,len(source))

                else: destination = self.lookup_piles(action.get("destination"))

                distribution = action.get("cards_to_distribute")

                # Validating that the source and destination are valid
                if source in self._round_piles and (destination in self._round_piles or self.player_pile_exists(destination)): 
                    if distribution == "all": 
                        distribution = len(source)

                    if destination in self._round_piles:
                        source, destination = self._round_piles.get(source), self._round_piles.get(destination)
                        self.distribute_cards(self.lookup_piles(source), self.lookup_piles(destination), distribution)
                    else:  
                        while len(source)>0: 
                            for player in self._players: 
                                player_pile = self.lookup_piles(source, player)
                                self.distribute_cards(self.lookup_piles(source), pile, 1)

                        for c in range(len(source)+1):  
                                self.distribute_cards(self.round_piles(source), self.ronud_piles(destination), c)
                        # LIMITATION - it's not possible to trigger shuffling just yet here ? How do I trigger shuffling for an empty draw pile from the discard? 
                        if isinstance(cards, int): 
                            if len(source)>=cards :
                                self.distribute_cards(self.round_piles("source"), self.round_piles("destination"), c)
                            else: raise IndexError("There are not enough cards left in the deck to match the input distribution")

                        # elif destination in self.round_player_piles: 
                        #     return NotImplementedError("Lol good luck")

                else: raise ValueError("You entered an invalid pile_name")

        # # Here I would check the build conditions and have a modular builder that would either populate 
        # self.drawpile = Pile.DrawPile(drawpile_cardlist, False)
        # self.drawpile.shuffle()

        # # Need to add some code that checks if the playpile comes pre-populated etc
        # self.playpile = Pile.PlayPile()        

    def player_pile_exists(self, pilename): 
        for player in self._players: 
            if pilename in player: return True
        return False

    def new_game_session(self): 
        # if self._end_condition in implemented_end_conditions:
        self._round_piles = dict()
        self.pre_round_config()
        # for player in self._players: 
        #     player.print_hand()
        round_counter = 1
        round_active = True
        while self.round_counter <= self.round_limit: 
            self.play_round(self.round_counter)
            round_active = self.check_round_end_condition()


        # self.play_round()

    def play_round(self, round_counter): 
        # for ACTIVE player?
        self.cards_played = []
        while round_active: 
            for action in self.round_flow: 
                print(action)
                if action["action_type"] == "play": 
                    for player in self._players:
                        played_move = self.play(player, action.get("valid_moves")) 
                        
                        if played_move == "distribute_card":

                if action.get("action_type") == "eval": 
                    ranking_criteria = action.get("ranking_criteria")
                    if action.get("pile") in self.round_piles: 
                        pile = self.round_piles(action.get("pile"))
                        ranking_criteria = action.get("ranking_criteria")
                        self.round_winning_player = pile.highest_card_in_pile(pile, ranking_criteria)

    def play(self, player, valid_moves):
        """"""
        # chosen_move = player.chose_move()
        # # for chosen_move calculate valid card combinations 
        # player.take_move(chosen_move)
        cards_on_table = self.round_piles.get("player").get("cards_on_table")
        played_card = {player.choose_card([cards_on_table[0]]): player}
        self.distribute_card(cards_on_table, play_pile, played_card)


    def lookup_piles(self, pile_name, player=None): 
        """Returns the pile object corresponding to a pile_name in self._round_piles, or the corresponding player pile object if a player object is provided"""

        if not player: 
            if pile_name in self._round_piles: 
                return self._round_piles.get(pile_name)
            elif self.player_pile_exists(pile_name): 
                raise ValueError("You referred to a player pile without specifying which player you wanted to play.")
            else: raise ValueError("You looked up a pile that hasn't been initialised yet.")
                
        elif isinstance(player, Player.Player): 
            if pile in player: 
                return player._round_piles[pile_name]
        elif isinstance(player, list): 
            raise NotImplementedError("You're gonna have to go through this function player by player instead of trying to pass in a list.")

    
    def set_round_pile(self, pile_name, visible, player=None):
        # print(pile, type(pile))
        if isinstance(pile_name, str):
            if not player: 
                if pilename not in self._round_piles: 
                    self._round_piles.update({pilename: Pile.Pile(visible, pile_name)})
                else: return NotImplementedError("A pile already exists for that name.")
        else: raise ValueError("Your pile name wasn't a valid string")
    
    # def track_plays(self, ): 

    # @property 
    # def round_end_conditions(self, end_condition=None, pile): 
    #     return self._round_end_conditions
    
    # @round_end_conditions.setter
    # def round_end_conditions(self, end_condition=None, pile=None):
    #     if end_condition and end_condition not in self._round_end_conditions: 
    #         self.round_end_conditions.update(end_condition, pile)
    
    # @property
    # def round_player_piles(self, pile):
    #     """Returns a dictionary with the player as the key, and the pile as an inner dictionary containing the pilename as the key and the pile object as the contents"""
    #     return self._round_player_piles
    
    # @round_player_piles.setter
    # def round_player_piles(self, pile):
    #     for player in self._players: 
    #         # How to add a new list to the player hands 
    #         player_formatted_pile = {f"{player}_{pilename}": pile_object
    #         for pilename, pile_object in pile.items()
    #         } 
    #         self.player.update({player: pile_object})

    def distribute_cards(self, source, destination, cards=None): 
        """Takes in a source pile, destination pile, and either a list of cards or an int to run distribute_card on each corresponding card from the source_deck"""
        if isinstance(cards, list):
            for c in card: 
                self.distribute_card(source,destination,c)
        elif isinstance(cards, int):
            for c in range(card+1):
                self.distribute_card(source, destination, c)
        else: return ValueError("Your cards input was not a list or an int.")

    def distribute_card(self, source, destination, card_owner=None): 
        if card in source and destination in self._round_piles: 
            if source>=0: 
                if source.behaviour_on_empty.get("behaviour") == "block":
                    return False
        # elif self.behaviour_on_empty.get("behaviour") == "shuffle_pile" and self.behaviour_on_empty.get("source") in self.
            source.pop(card)
            destination.append(card)

        else: return ValueError("You cannot distribute non-existent cards, nor can you distribute cards from or to a non-existent pile.")
