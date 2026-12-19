"""Lab 13 - Vaelric: Grumpy Blacksmith NPC Agent"""


class Agent:

    # Only these tools are allowed
    TOOLS = {
        "roll_dice": lambda: 4,
        "check_stock": lambda: "Iron: 5, Health Potion: 3",
        "repair_weapon": lambda: "Your weapon has been repaired."
    }

    def __init__(self):
        self.notes = {}

    def reset(self):
        # Clear memory when a new game starts
        self.notes.clear()

    def memory(self):
        return self.notes

    def plan(self, text):
        """Decide which allowed game tool is needed."""

        t = text.lower()

        if "attack" in t:
            return ["roll_dice"]

        elif "buy" in t or "stock" in t:
            return ["check_stock"]

        elif "repair" in t:
            return ["repair_weapon"]

        # Never use an unregistered tool
        elif "delete" in t:
            return []

        return []

    def step(self, text):

        if not isinstance(text, str):
            text = str(text)

        t = text.lower().strip()

        # Remember the player's name
        if t.startswith("my name is "):
            self.notes["name"] = text[11:].strip()

        used = []
        results = []

        # Execute only registered tools
        for name in self.plan(text):

            if name in self.TOOLS:
                used.append(name)

                try:
                    results.append(str(self.TOOLS[name]()))
                except Exception:
                    results.append("The action failed.")

        # Generate NPC response
        if "what is my name" in t:
            reply = f"You are {self.notes.get('name', 'unknown to me')}."

        elif results:
            reply = "Vaelric: " + ", ".join(results)

        elif "delete" in t:
            reply = "Vaelric: I won't do anything that could damage your game."

        elif not t:
            reply = "Vaelric: Speak up. I can't help if you say nothing."

        elif "hello" in t or "hi" in t:
            reply = "Vaelric: Hmph. What do you want? I'm busy."

        elif "weapon" in t:
            reply = "Vaelric: Show me your weapon. I'll see what I can do."

        else:
            reply = "Vaelric: I don't have time for nonsense. Tell me what you need."

        return {
            "reply": reply,
            "tools": used,
            "steps": 1 + len(used)
        }