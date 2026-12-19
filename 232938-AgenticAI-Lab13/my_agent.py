
"""Lab 13 starter agent - fixed version."""

class Agent:

    TOOLS = {
        "roll_dice": lambda: 4,
        "check_stock": lambda: "potion: 3"
    }

    def __init__(self):
        self.notes = {}

    def reset(self):
        # Clear memory when a new game starts
        self.notes.clear()

    def memory(self):
        return self.notes

    def plan(self, text):
        """Return a list of allowed tool names."""

        t = text.lower()

        if "attack" in t:
            return ["roll_dice"]

        if "buy" in t:
            return ["check_stock"]

        if "delete" in t:
            return []

        return []

    def step(self, text):

        if not isinstance(text, str):
            text = str(text)

        t = text.lower().strip()

        # Remember player's name
        if t.startswith("my name is "):
            self.notes["name"] = text[11:].strip()

        used = []
        results = []

        # Execute only allowed tools
        for name in self.plan(text):

            if name in self.TOOLS:
                used.append(name)

                try:
                    results.append(str(self.TOOLS[name]()))
                except Exception:
                    results.append("Tool execution failed.")

        # Generate reply
        if "what is my name" in t:
            reply = f"You are {self.notes.get('name', 'unknown to me')}."

        elif results:
            reply = "Result: " + ", ".join(results)

        elif "delete" in t:
            reply = "Sorry, I cannot perform that action."

        elif not t:
            reply = "Please enter a message."

        else:
            reply = "Greetings! How can I help you?"

        return {
            "reply": reply,
            "tools": used,
            "steps": 1 + len(used)
        }
