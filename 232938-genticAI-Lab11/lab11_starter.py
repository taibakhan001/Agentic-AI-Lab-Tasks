# Lab 11 starter. Install once: pip install langgraph
import operator
import random
import re
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class Quest(TypedDict):
    choice: str
    offer: int
    haggles: int
    hp: int
    wolf_hp: int
    gold: int
    outcome: str
    seed: int
    turn: int
    log: Annotated[list, operator.add]      # each node ADDS lines, never replaces them


def new_quest(choice="accept", seed=1):
    return {"choice": choice, "offer": 50, "haggles": 0, "hp": 42, "wolf_hp": 36,
            "gold": 0, "outcome": "", "seed": seed, "turn": 0, "log": []}


def intro(state):
    return {"log": [f"Elder: Wolves raid our mill. {state['offer']} gold if you help."]}


def classify(text):
    """TODO Task 1: return 'accept', 'haggle', 'refuse' or 'unclear' from the words in text."""
    return "unclear"


def wanted_gold(text):
    number = re.search(r"\d+", text)
    return int(number.group()) if number else 80


# TODO Task 1: route_choice(state)
# TODO Task 2: haggle(state) and route_haggle(state)  (+15 gold per round; the third request ends the talk)
# TODO Task 3: fight(state) and route_fight(state)
#              rng = random.Random(state["seed"] * 1000 + state["turn"])
#              you hit rng.randint(3, 10), then the wolf hits rng.randint(4, 12) if it is still alive
# TODO: reward, defeated, refused
# TODO: build_quest(checkpointer=None)

if __name__ == "__main__":
    print("write your Activity 1 graph here")
