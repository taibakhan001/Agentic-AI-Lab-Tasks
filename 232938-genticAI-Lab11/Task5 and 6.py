
import operator
import random
import re
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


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


# Task 1: Classify Player Choice

def classify(text):
    text = text.lower()

    # Check negative words first
    if re.search(
        r"\b(no|not|never|don't|doesn't|won't|cannot|can't|refuse|decline)\b",
        text
    ):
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
        "log": ["You defeated the wolf and received the gold."]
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
        "log": ["The elder refused your request."]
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
            f"Elder increases the offer to {new_offer} gold."
        ]
    }


def route_haggle(state):
    target = wanted_gold(state["choice"])

    if state["offer"] >= target:
        return "fight"

    if state["haggles"] >= 3:
        return "refused"

    return "haggle"


# Task 3: Fight Loop

def fight(state):
    rng = random.Random(
        state["seed"] * 1000 + state["turn"]
    )

    wolf_hp = state["wolf_hp"] - rng.randint(3, 10)

    hp = state["hp"]

    if wolf_hp > 0:
        hp -= rng.randint(4, 12)

    return {
        "hp": hp,
        "wolf_hp": wolf_hp,
        "turn": state["turn"] + 1,
        "log": [
            f"Fight round {state['turn'] + 1}: "
            f"Player HP = {hp}, Wolf HP = {wolf_hp}"
        ]
    }


def route_fight(state):
    if state["wolf_hp"] <= 0:
        return "reward"

    if state["hp"] <= 0:
        return "defeated"

    return "fight"


# Task 5: Ask the Player

def ask(state):
    answer = interrupt(
        "Do you accept, haggle or refuse?"
    )

    return {"choice": answer}


# Build Quest Graph

def build_quest(checkpointer=None, interactive=False):

    g = StateGraph(Quest)

    g.add_node("intro", intro)
    g.add_node("haggle", haggle)
    g.add_node("fight", fight)
    g.add_node("reward", reward)
    g.add_node("defeated", defeated)
    g.add_node("refused", refused)

    if interactive:
        g.add_node("ask", ask)
        g.add_edge(START, "ask")

        g.add_conditional_edges(
            "ask",
            route_choice,
            {
                "accept": "fight",
                "haggle": "haggle",
                "refuse": "refused",
                "unclear": "refused"
            }
        )

    else:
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

    g.add_conditional_edges(
        "fight",
        route_fight,
        {
            "fight": "fight",
            "reward": "reward",
            "defeated": "defeated"
        }
    )

    g.add_edge("reward", END)
    g.add_edge("defeated", END)
    g.add_edge("refused", END)

    return g.compile(checkpointer=checkpointer)


# Main: Task 6

if __name__ == "__main__":

    app = build_quest()

    # Task 6: Path Coverage

    print("== Task 6: path coverage")

    covered = set()

    choices = [
        "Yes, I will help",
        "Pay me more gold",
        "Give me 200 gold",
        "No way"
    ]

    for choice in choices:

        for seed in range(100):

            state = new_quest(choice, seed=seed)

            for event in app.stream(
                state,
                stream_mode="updates"
            ):
                covered.update(event.keys())

    all_nodes = {
        "intro",
        "haggle",
        "fight",
        "reward",
        "defeated",
        "refused"
    }

    missing = sorted(all_nodes - covered)

    print(
        f"nodes covered: {len(covered & all_nodes)} "
        f"of {len(all_nodes)} | missing: {missing}"
    )

    # Tricky Sentences

    print("\n== Task 6: tricky sentences")

    tricky_sentences = [
        "I will not help",
        "I know, yes",
        "Maybe later"
    ]

    for sentence in tricky_sentences:
        print(f"'{sentence}' -> {classify(sentence)}")

    # Graph Diagram

    print("\n== Task 6: graph diagram")

    print(app.get_graph().draw_mermaid())
