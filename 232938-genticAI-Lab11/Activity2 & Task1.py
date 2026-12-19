
import operator
import re
from typing import Annotated, TypedDict
from langgraph.graph import END, START, StateGraph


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


# Activity 2 and Task 1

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


# Task 1: Classify player choice

def classify(text):
    text = text.lower()

    if any(word in text for word in ["no", "refuse", "never", "not", "decline"]):
        return "refuse"

    if any(word in text for word in ["more", "pay me", "gold", "offer", "increase"]):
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
        "log": ["Quest completed! You received the gold."]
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
        "log": ["You refused the elder's offer."]
    }


# Task 1 graph

def task1_graph():
    g = StateGraph(Quest)

    g.add_node("intro", intro)
    g.add_node("reward", reward)
    g.add_node("defeated", defeated)
    g.add_node("refused", refused)

    g.add_edge(START, "intro")

    g.add_conditional_edges(
        "intro",
        route_choice,
        {
            "accept": "reward",
            "haggle": "refused",
            "refuse": "refused",
            "unclear": "refused"
        }
    )

    g.add_edge("reward", END)
    g.add_edge("defeated", END)
    g.add_edge("refused", END)

    return g.compile()


if __name__ == "__main__":
    app = task1_graph()

    choices = [
        "Yes, I will help",
        "No way"
    ]

    for choice in choices:
        result = app.invoke(new_quest(choice))
        print(
            choice,
            "-> outcome =", result["outcome"],
            "gold =", result["gold"]
        )
