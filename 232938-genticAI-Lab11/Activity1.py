
import operator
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


print(activity1().invoke({"name": "Aria", "log": []})["log"])
