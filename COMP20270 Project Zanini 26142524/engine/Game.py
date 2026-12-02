import os

import copy
import json 
# import json_stream

import yaml
# Apparently allows you to not have to define loader and dumper each time you call to YAML
try:
    from yaml import CLoader as Loader, CDumper as Dumper
except ImportError:
    from yaml import Loader, Dumper

import Card
import Pile
import Player
# import Effect


class Game(): 
    def __init__(self, game_file, players, number_of_cpu, *args): 
        if game_file: 
            # 3. Deserialize back into Book objects using JsonMixin.from_dict()
            with open(str(game_file), "r", encoding="utf-8") as f:
                self._game_yaml = yaml.full_load(f)

                # print(yaml.dump(self._game_yaml, default_flow_style=False))
                self.name = self._game_yaml.get("game_metadata").get("name")

                # self._strategies = self._game_yaml("valid_strategies")

                ### GAME CONFIG
                self._game_config = self._game_yaml.get("game_config")
                # Need to define valid strategy logic sometime
            
                # Sets player details
                self.valid_player_counts = self._game_yaml.get("player_config").get("valid_player_counts")
                self.set_players(players)

                ### Dealer Config
                dealer = self._game_yaml.get("game_config").get("dealer")
                if dealer.get("dealer_enabled"): 
                    import Dealer
                    self.set_dealer()

                ### Deck Config
                try: 
                    set_deck(self._game_yaml.get("deck_config"))
                except Deck.IllegalCardError as error: 
                    print(error)


                ## Set card rankings:
                card_config = self._game_yaml.get("card_config")
                # need to figure out what to do with this once I get to the game state 
                self.base_value_order = card_config.get("base_order")

                # ## Set card effects
                # enabled_effects = card_config.get("card_effects")
                # self.card_triggers = {}
                # for trigger in card_config.get("effect_triggers"): 

                # ### Play Rules 
                # play_rules = self._game_yaml.get("play_rules")

                self.attribute_rakning_order = play_rules.get("attribute_ranking_order")

                ## This needs to be established as an actual check that'll get run
                # self.allowed_combinations = play_rules.get("allowed_combinations")
                
                # ### Match Setter
                # match_rules = self._game_yaml.get("session_config")


                ### Round setter 
                round_config = self._game_yaml.get("rounds_config")
                self.round_end_condition = round_config.get("round_end_condition")

                self.pre_round_actions = round_config.get("pre_round_actions")


    # def game_state(self): 

    
    # Trying to figure out if it makes sense for the 
    def players(self): 
        return self._players
    
    def set_players(self, players): 
        # Already defined in the gamepicker # Check that player array is valid and within the player_range
        if len(dict(players)) not in self.valid_player_counts: 
            raise ValueError("You have entered an invalid amount of players")

        
        self._players = {}
        for p in players: 
            # print(p)
            
            # Nasty dumb if statements to manually check the strategy chosen for each player, initialise an object corresponding to that strategy, and add the player to the dictionary.
            if p["Strategy"].lower() == "random":
            # Need to check if this is the right syntax
                new_player = Player.Random(p["Name"])
            elif p["Strategy"].lower() == "greedy": 
                new_player = Player.Greedy()
            # 
            # elif p["Strategy"].lower() == "tactical": 
            #     new_player = Player.Tactical(p)
            else: raise ValueError("You entered an invalid strategy.")

            self._players.update({"Number":p["Number"], "Player":new_player})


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
        else: raise Deck.IllegalCardError(f"Illegal Cards: {illegal}")
        return self.deck  

    def check_for_illegal_cards(self, card_list): 
        """Function that takes an input card_list, and returns a list of illegal cards if any, and None if all cards are legal.""" 
        illegal = []
        for card in card_list:
            if card[0] not in self.legal_values and card[1] not in self.legal_suits: 
                illegal.append(card)
        if illegal != []: return illegal
        else: return None


    def clear_pile(self, source=None, destination=None): 
        if isinstance(pile, Pile) and isinstance(destination, Pile): 
            # Code to transfer the cards from source to destination 
            ## TODO - implement a getter and setter 
            for card in source:
                destination.append(card)
                source.remove(card)
        
        # Is this the right kind of error?
        else: raise TypeError("You must include a valid source and destination for the clear_pile effect")
                

                
                



    # def pile_constructor(self, piles): 
    
    # def hand_constructor

    def pre_round_actions(self): 
        self.round_piles = dict()
        # Series of checks on if the action to be taken 
        for action in self.pre_round_actions:
            if action.get("action_type") == "generate_pile":
                # if not action.get("source"):
                for pile in action.get("pile"):
                    ## Need to figure out how I can the the pilename as the key for the new pile that's been created
                    self.generate_round_pile(pile)

            elif action.get("action_type") == "distribute_cards": 
                self.distribute_cards(action.get("source"), action.get("destination"), card_list)
                








        # Here I would check the build conditions and have a modular builder that would either populate 
        self.drawpile = Pile.DrawPile(drawpile_cardlist, False)
        self.drawpile.shuffle()

        # Need to add some code that checks if the playpile comes pre-populated etc
        self.playpile = Pile.PlayPile()

        # Player hands 
        for player in self._players:
            player.choose_move()

    def generate_round_pile(self, pilename):
        if action.get("player_hands"): 
            for pile in action.get("player_hands"): 
                for player in self._players: 
                    # How to add a new list to the player hands 
                    self.round_piles.get(player).update({pile: Pile.Hand()})
        else: self.round_piles.update({pile: Pile.Pile()})

    def distribute_cards(self, source, destination, cards): 
        if source in self.round_piles and destination in self.round_piles: 
            source = self.round_piles.get(str(source))
            destination = self.round_piles.get(str(destination))
        else: return ValueError("You cannot distribute cards from or to a non-existent pile.")

        
    def new_game_session(self): 
        # if self._end_condition in implemented_end_conditions:
        self.pre_round_actions()

        self.new_round()


    def new_round(self): 
        # for ACTIVE player?
        for player in self.active_player_list: 
            self.distribute_cards()
            for player in self.active_player_list: 
                player.take_turn()
    

    # def distribute_card(self, ):
            

    # def write_statistics(self): 
    #     if os.


    



