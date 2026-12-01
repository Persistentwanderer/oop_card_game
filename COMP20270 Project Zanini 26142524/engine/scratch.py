import Card
import Pile
import Game
# import Player


# card_list = [[1,1], [1,2], [1,4],[2,3]]
player_dict = dict({{"Number": 1, "Strategy": "Random", "Name": "Steven"}, {"Number": 2, "Strategy": "Random", "Name": "Steven"}})
# c = Card.Card(1,1)
# d = Pile.Deck(card_list, True)

g = Game.Game("/Users/alfie/Documents/code/oop_card_game/COMP20270 Project Zanini 26142524/games/template/template_easy.yaml", player_dict, None)
g.players()
# g.new_game_session()


# print(c)
# p = Player.Player(1,"Hello","random")

print(g._deck)
# print(d)
# print(p)
