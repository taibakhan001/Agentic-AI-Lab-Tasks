
from lab12_npc import NPC

npc = NPC()

for text in ["Where is the mill?", "I want to buy a potion", "Is there a dragon?"]:
    print(text, "->", npc.reply(text))
