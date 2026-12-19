
import operator
import random
import re
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import MemorySaver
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


# Task 1: Classify Player Choice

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


# Build Complete Quest Graph

def build_quest(checkpointer=None):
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


# Main: Tasks 1, 2, 3 and 4

if __name__ == "__main__":

    # Task 1: Three choices

    app = build_quest()

    print("== Activity 2 / Task 1: three choices")

    choices = [
        "Yes, I will help",
        "Pay me more gold",
        "Give me 200 gold",
        "No way"
    ]

    for choice in choices:
        result = app.invoke(new_quest(choice))

        print(
            f"'{choice}' -> "
            f"outcome={result['outcome']} "
            f"gold={result['gold']} "
            f"haggles={result['haggles']}"
        )

    # Task 2: Haggling path

    print("\n== Task 2: path of a haggling player")

    path = []

    for event in app.stream(
        new_quest("Pay me more gold"),
        stream_mode="updates"
    ):
        path.extend(event.keys())

    print(" -> ".join(path))

    # Task 3: Run 100 fights

    print("\n== Task 3: 100 fights")

    won = 0
    lost = 0

    for seed in range(100):
        result = app.invoke(
            new_quest("Yes, I will help", seed=seed)
        )

        if result["outcome"] == "won":
            won += 1
        else:
            lost += 1

    print(f"won {won} | lost {lost}")

    print("\nrecursion limit 3")

    try:
        app.invoke(
            new_quest("Yes, I will help"),
            config={"recursion_limit": 3}
        )

    except Exception as e:
        print(type(e).__name__)

    # Task 4: Save Progress using MemorySaver

    print("\n== Task 4: Save Progress")

    memory = MemorySaver()

    saved_app = build_quest(checkpointer=memory)

    config1 = {
        "configurable": {
            "thread_id": "player-1"
        }
    }

    # Run and save player 1 progress

    result = saved_app.invoke(
        new_quest("Yes, I will help"),
        config=config1
    )

    # Count checkpoints

    checkpoints = len(list(memory.list(config1)))

    print(
        f"player-1 outcome: {result['outcome']} "
        f"| checkpoints: {checkpoints}"
    )

    # Check player 2 state

    config2 = {
        "configurable": {
            "thread_id": "player-2"
        }
    }

    player2_state = saved_app.get_state(config2).values

    print("player-2 state:", player2_state)
