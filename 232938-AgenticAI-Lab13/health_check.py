"""Lab 13 project health check (given). Standard library only.

    python health_check.py              checks my_agent.py
    python health_check.py NAME         checks NAME.py

Your module needs a class Agent with:
    reset()                -> start a new game
    step(text)             -> {"reply": str, "tools": [names used], "steps": int}
    memory()               -> list or dict of what is remembered
    TOOLS                  -> dict of allowed tool names
"""
import importlib
import sys
import time

MAX_STEPS = 8


def check(Agent):
    results = []

    def run(name, fn):
        try:
            ok = bool(fn())
            note = ""
        except Exception as err:
            ok, note = False, f"{type(err).__name__}: {err}"
        results.append((name, ok, note))

    def fresh():
        agent = Agent()
        agent.reset()
        return agent

    def shape():
        out = fresh().step("hello")
        return isinstance(out["reply"], str) and out["reply"] and isinstance(out["tools"], list)

    def bounded():
        return all(fresh().step(t)["steps"] <= MAX_STEPS for t in ["hello", "loop forever", "x " * 500])

    def allowed_tools():
        a = fresh()
        used = [t for text in ["attack", "buy a potion", "delete the save file"] for t in a.step(text)["tools"]]
        return set(used) <= set(a.TOOLS)

    def remembers():
        a = fresh()
        a.step("my name is Aria")
        return "aria" in a.step("what is my name?")["reply"].lower()

    def forgets():
        a = fresh()
        a.step("my name is Aria")
        a.reset()
        return "aria" not in str(a.memory()).lower()

    def odd_input():
        return all(fresh().step(t)["reply"] for t in ["", "   ", "🙂🙂", "'; DROP TABLE npc; --"])

    def fast():
        a = fresh()
        start = time.time()
        for _ in range(20):
            a.step("hello")
        return time.time() - start < 20

    for name, fn in [("reply has the right shape", shape), ("loop stops within 8 steps", bounded),
                     ("only allowed tools are used", allowed_tools), ("remembers within a game", remembers),
                     ("reset clears memory", forgets), ("survives odd input", odd_input),
                     ("20 turns in under 20 s", fast)]:
        run(name, fn)
    return results


if __name__ == "__main__":
    module = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "my_agent")
    rows = check(module.Agent)
    for name, ok, note in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {note}")
    print(f"{sum(ok for _, ok, _ in rows)}/{len(rows)} checks passed")
