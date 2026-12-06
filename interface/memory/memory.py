import json
import os


MEMORY_FILE = os.path.join(
    os.path.dirname(__file__),
    "memory.json"
)


def load_memory():
    """Load LEO's saved memory."""

    if not os.path.exists(MEMORY_FILE):
        return {
            "plan": [],
            "tasks": [],
            "notes": []
        }

    try:
        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return {
            "plan": [],
            "tasks": [],
            "notes": []
        }


def save_memory(memory):
    """Save LEO's memory permanently."""

    with open(
        MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            memory,
            file,
            indent=4,
            ensure_ascii=False
        )


def get_plan():
    """Get LEO's current plan."""

    memory = load_memory()

    return memory.get("plan", [])


def set_plan(plan):
    """Replace LEO's current plan."""

    memory = load_memory()

    memory["plan"] = plan

    save_memory(memory)


def add_to_plan(item):
    """Add something to LEO's plan."""

    memory = load_memory()

    if item not in memory["plan"]:
        memory["plan"].append(item)

    save_memory(memory)


def remove_from_plan(item):
    """Remove something from LEO's plan."""

    memory = load_memory()

    memory["plan"] = [
        plan_item
        for plan_item in memory["plan"]
        if plan_item.lower() != item.lower()
    ]

    save_memory(memory)


def clear_plan():
    """Clear LEO's entire plan."""

    memory = load_memory()

    memory["plan"] = []

    save_memory(memory)