import os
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


class Game(): 
    def __init__(self, game_file, players, number_of_cpu, *args): 
        if game_file: 
            # 3. Deserialize back into Book objects using JsonMixin.from_dict()
            with open(str(game_file), "r", encoding="utf-8") as f:
                self._game_yaml = yaml.full_load(f)

                # print(yaml.dump(self._game_yaml, default_flow_style=False))
                self.name = self._game_yaml.get("game_metadata").get("name")

                
                # GAME CONFIG
                self._game_config = self._game_yaml.get("game_config")
                ## Need to define valid strategy logic sometime
            
                # Sets player details
                self.valid_player_counts = self._game_config.get("player_config").get("valid_player_counts")
                self.players(players)

                # # Handles games with one dealer
                dealer = self._game_yaml.get("game_config").get("dealer")
                if dealer.get("dealer_enabled"): 
                    import Dealer
                    self.set_dealer()
                # # Runs the base deck constructor
                # deck_constructor = self._game_yaml["deck_constructor"]
                # self._base_deck = Pile.Deck(deck_constructor)

    @property
    def players(self, players): 
        return self._players
    
    @players.setter
    def players(self, players): 
        # Already defined in the gamepicker # Check that player array is valid and within the player_range
        if len(dict(players)) not in self.valid_player_counts: 
            raise ValueError("You have entered an invalid amount of players")
        self._players = {}
        for p in players: 
            # Need to check if this is the right syntax
            self._players.update(Player(p))

        return self._players
        
    # need to add legal_cards and other elements 
    def deck_constructor(card_array):
        Pile.Deck(card_array, true)

        

    # def pile_constructor(self, piles): 
    
    # def hand_constructor




    def list_players(self): 
        return self._player_list
        
    # def new_game_session(self): 
    #     if self._end_condition in implemented_end_conditions
    #     self.new_round()
        

    def new_round(self): 
        # for ACTIVE player?
        for player in self.active_player_list: 
            self.distribute_cards()
            for player in self.active_player_list: 
                player.take_turn()
    

    # def distribute_card(self, ):
            

    # def write_statistics(self): 
    #     if os.


