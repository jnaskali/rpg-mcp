import logging
import os
import random
import re
from typing import Literal
from fastmcp import FastMCP

# Initialize FastMCP server with explicit dependencies
# This ensures 'faker' is available if the server is installed/run in a fresh environment
mcp = FastMCP(
    "RPG Assistant",
    dependencies=["faker"]
)

# Get the internal logger
logger = logging.getLogger(__name__)

@mcp.tool()
def check_success(
    probability: int = 80,
    critical_success: int = 5,
    critical_failure: int | None = None
) -> str:
    """
    Check for success based on a given probability.

    Args:
        probability: Chance of success (0-100). Default 80.
        critical_success: Top % range for critical success (0-50). Default 5.
        critical_failure: Bottom % range for critical failure. Defaults to critical_success value.
    """
    # Validation
    if not (0 <= probability <= 100):
        return "Error: Probability must be between 0 and 100."

    if critical_failure is None:
        critical_failure = critical_success

    if not (0 <= critical_success <= 50) or not (0 <= critical_failure <= 50):
        return "Error: Critical ranges must be between 0 and 50."

    roll = random.randint(1, 100)
    logger.debug(f"Roll: {roll} (Prob: {probability}, Crit+: {critical_success}, Crit-: {critical_failure})")

    if critical_failure > 0 and roll <= critical_failure:
        return f"Rolled {roll}: Critical Failure!"
    if critical_success > 0 and roll >= (101 - critical_success):
        return f"Rolled {roll}: Critical Success!"
    if roll <= probability:
        return f"Rolled {roll}: Success!"
    return f"Rolled {roll}: Failure!"

@mcp.tool()
def roll_dice(expr: str) -> str:
    """
    Roll dice using RPG notation (e.g., '2d6', '1d20+5').
    """
    expr = expr.strip().lower()
    m = re.fullmatch(r'(\d+)d(\d+)([+-]\d+)?', expr)

    if not m:
        return f"Invalid notation '{expr}'. Use format like '2d6' or '1d20+4'."

    count, sides, mod = int(m[1]), int(m[2]), int(m[3] or 0)

    if count < 1 or sides < 1:
        return "Error: Dice count and sides must be positive."
    if count > 100:
        return "Error: Too many dice (max 100)."

    rolls = [random.randint(1, sides) for _ in range(count)]
    total = sum(rolls) + mod
    mod_str = f"{mod:+d}" if mod else ""

    return f"Rolling {expr}: {rolls}{mod_str} = {total}"

@mcp.tool()
def generate_event() -> str:
    """Generate a random abstract RPG event."""
    subjects = [
        "Hope", "Desire", "Opportunity", "Knowledge", "Joy", "Trust",
        "Wealth", "Power", "Health", "Wisdom", "Courage",
        "Mystery", "Change", "Choice", "Action", "Surprise", "Balance",
        "Harmony", "Unity", "Creativity", "Innovation", "Exploration",
        "Challenge", "Danger", "Conflict", "Fear", "Greed", "Despair",
        "Loss", "Pain", "Lies", "Deceit", "Betrayal"
    ]
    actions = [
        "%s increases", "%s decreases",
        "Attention shifts away from %s", "Attention is drawn towards %s",
        "Meaning of %s is revealed", "Meaning of %s is obscured",
        "Opportunity for %s appears", "Opportunity for %s vanishes",
        "Conflict arises through %s", "Conflict subsides through %s",
        "Support emerges through %s", "%s inspires action"
    ]
    objects = [
        "for player in a positive way", "for player in a negative way",
        "for a new NPC", "for an NPC taking action",
        "as a positive event towards NPC", "as a negative event towards NPC",
        "as a positive setting detail", "as a negative setting detail"
    ]

    sub = random.choice(subjects)
    act = random.choice(actions)
    obj = random.choice(objects)
    return f"{act % sub} {obj}."

@mcp.tool()
def generate_name(count: int = 1, gender: Literal["male", "female", "random"] = "random", locale: str = "en_US") -> str:
    """
    Generate random modern names.
    Args:
        count: Number of names (1-50).
        gender: 'male', 'female', or 'random'.
        locale: Locale code (e.g., 'en_US', 'de_DE', 'fr_FR').
    """
    # Lazy import to keep startup fast if tool isn't used
    from faker import Faker

    if count < 1 or count > 50:
        return "Error: Count must be between 1 and 50."

    try:
        fake = Faker(locale)
    except Exception:
        return f"Error: Invalid locale '{locale}'."

    results = []
    for _ in range(count):
        current_gender = gender if gender != "random" else random.choice(["male", "female"])
        name = fake.name_male() if current_gender == "male" else fake.name_female()
        results.append(name)

    if count == 1:
        return results[0]
    return "\n".join(f"{i+1}. {n}" for i, n in enumerate(results))

@mcp.tool()
def generate_address(count: int = 1, locale: str = "en_US") -> str:
    """Generate random addresses."""
    from faker import Faker

    try:
        fake = Faker(locale)
    except Exception:
        return f"Error: Invalid locale '{locale}'."

    results = [fake.address().replace('\n', ', ') for _ in range(count)]

    if count == 1:
        return results[0]
    return "\n".join(f"{i+1}. {addr}" for i, addr in enumerate(results))

@mcp.tool()
def generate_corporation() -> str:
    """Generate a random corporation name from the local file."""
    # Robust file path handling
    script_dir = os.path.dirname(os.path.abspath(__file__))
    corp_file = os.path.join(script_dir, "corporation-names.txt")

    try:
        with open(corp_file, 'r', encoding='utf-8') as f:
            names = [line.strip() for line in f if line.strip()]

        if not names:
            return "Error: corporation-names.txt is empty."

        return random.choice(names)
    except FileNotFoundError:
        return "Error: corporation-names.txt not found."
    except Exception as e:
        return f"Error reading file: {str(e)}"

# Standard entry point
# FastMCP handles the execution loop automatically.
# Run with `fastmcp run app.py` for stdio (default)
# Run with `fastmcp run app.py --transport sse` for HTTP/SSE
if __name__ == "__main__":
    mcp.run()
