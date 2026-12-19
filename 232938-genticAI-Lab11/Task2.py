
import operator
import re
from typing import Annotated, TypedDict
from langgraph.graph import END, START, StateGraph


# Activity 1

class Hello(TypedDict):
    name: str
    log: Annotated[list, operator.add]


def greet(state):
    return {"log": [f"Guard: Halt, {state['name']}!"]}


def farewell(state):
    return {"log": ["Guard: You may pass."]}


def activity1():
    g = StateGraph(Hello)
    g.add_node("greet", greet)
    g.add_node("farewell", farewell)

    g.add_edge(START, "greet")
    g.add_edge("greet", "farewell")
    g.add_edge("farewell", END)

    return g.compile()


# Activity 2: Quest State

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
    log: Annotated[list, operator.add]


def new_quest(choice="accept", seed=1):
    return {
        "choice": choice,
        "offer": 50,
        "haggles": 0,
        "hp": 42,
        "wolf_hp": 36,
        "gold": 0,
        "outcome": "",
        "seed": seed,
        "turn": 0,
        "log": []
    }


def intro(state):
    return {
        "log": [
            f"Elder: Wolves raid our mill. {state['offer']} gold if you help."
        ]
    }


# Task 1: Player Choice

def classify(text):
    text = text.lower()

    if any(word in text for word in ["no", "not", "never", "refuse", "decline"]):
        return "refuse"

    if any(word in text for word in ["more", "gold", "pay me", "increase"]):
        return "haggle"

    if any(word in text for word in ["yes", "accept", "help", "agree"]):
        return "accept"

    return "unclear"


def route_choice(state):
    return classify(state["choice"])


def reward(state):
    return {
        "gold": state["offer"],
        "outcome": "won",
        "log": ["Quest completed!"]
    }


def defeated(state):
    return {
        "gold": 0,
        "outcome": "lost",
        "log": ["You were defeated by the wolf."]
    }


def refused(state):
    return {
        "gold": 0,
        "outcome": "refused",
        "log": ["Elder refused your request."]
    }


# Task 2: Haggling Loop

def wanted_gold(text):
    number = re.search(r"\d+", text)
    return int(number.group()) if number else 80


def haggle(state):
    new_offer = state["offer"] + 15

    return {
        "offer": new_offer,
        "haggles": state["haggles"] + 1,
        "log": [
            f"Elder: New offer is {new_offer} gold."
        ]
    }


def route_haggle(state):
    target = wanted_gold(state["choice"])

    if state["haggles"] >= 3 and state["offer"] < target:
        return "refused"

    if state["offer"] >= target:
        return "fight"

    return "haggle"


# Temporary fight node for Task 2.
# Actual fight mechanics will be added in Task 3.

def fight(state):
    return {
        "log": ["Ready to fight the wolf."]
    }


# Build Quest Graph

def build_quest():
    g = StateGraph(Quest)

    g.add_node("intro", intro)
    g.add_node("haggle", haggle)
    g.add_node("fight", fight)
    g.add_node("reward", reward)
    g.add_node("defeated", defeated)
    g.add_node("refused", refused)

    g.add_edge(START, "intro")

    g.add_conditional_edges(
        "intro",
        route_choice,
        {
            "accept": "fight",
            "haggle": "haggle",
            "refuse": "refused",
            "unclear": "refused"
        }
    )

    g.add_conditional_edges(
        "haggle",
        route_haggle,
        {
            "haggle": "haggle",
            "fight": "fight",
            "refused": "refused"
        }
    )

    g.add_edge("fight", END)
    g.add_edge("reward", END)
    g.add_edge("defeated", END)
    g.add_edge("refused", END)

    return g.compile()


if __name__ == "__main__":

    app = build_quest()

    # Test 1: Default target of 80 gold
    result = app.invoke(new_quest("Pay me more gold"))

    print("Pay me more gold")
    print("Offer:", result["offer"])
    print("Haggles:", result["haggles"])
    print("Outcome:", result["log"][-1])

    print()

    # Test 2: Request for 200 gold
    result = app.invoke(new_quest("Give me 200 gold"))

    print("Give me 200 gold")
    print("Offer:", result["offer"])
    print("Haggles:", result["haggles"])
    print("Outcome:", result["outcome"])
