
from lab12_npc import NPC

reply, calls = NPC().reply("I need a sword")

print("PASS" if calls == [("sell", "sword")] else "FAIL", calls)
