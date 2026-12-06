import os
import re
import json
import urllib.request
from pathlib import Path
import sys
import importlib.util

from dotenv import load_dotenv
from groq import Groq

from core.actions import LeoActions


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INTERFACE_FOLDER = PROJECT_ROOT / "interface"

MEMORY_FILE = (
    INTERFACE_FOLDER
    / "memory"
    / "memory.py"
)


# ============================================================
# MEMORY IMPORT
# ============================================================

memory_spec = importlib.util.spec_from_file_location(
    "leo_memory",
    MEMORY_FILE
)

if memory_spec is None or memory_spec.loader is None:

    raise ImportError(
        f"Could not load LEO memory file: {MEMORY_FILE}"
    )

memory_module = importlib.util.module_from_spec(
    memory_spec
)

memory_spec.loader.exec_module(
    memory_module
)

get_plan = memory_module.get_plan
add_to_plan = memory_module.add_to_plan
remove_from_plan = memory_module.remove_from_plan
clear_plan = memory_module.clear_plan


# ============================================================
# ENVIRONMENT
# ============================================================

ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(
    ENV_FILE,
    override=True
)


# ============================================================
# GROQ
# ============================================================

GROQ_API_KEY = os.getenv(
    "GROQ_API_KEY"
)

GROQ_MODEL = "openai/gpt-oss-20b"

groq_client = None

if GROQ_API_KEY:

    try:

        groq_client = Groq(
            api_key=GROQ_API_KEY
        )

        print(
            "LEO: Groq AI connected."
        )

    except Exception as error:

        print(
            f"LEO: Groq connection failed: {error}"
        )

else:

    print(
        "LEO: GROQ_API_KEY not found."
    )


# ============================================================
# QWEN / OLLAMA FALLBACK
# ============================================================

OLLAMA_URL = (
    "http://localhost:11434/api/chat"
)

OLLAMA_MODEL = "qwen3:4b"


# ============================================================
# LEO SYSTEM PROMPT
# ============================================================

LEO_SYSTEM_PROMPT = """
You are LEO, a personal desktop AI assistant.

Your personality:
- Helpful
- Fast
- Friendly
- Intelligent
- Clear
- Concise

You are running on the user's Windows PC.

You can:
- Open applications
- Close applications
- Open websites
- Search Google
- Search YouTube
- Answer questions
- Perform calculations
- Open files and folders
- Work with Telegram
- Work with email
- Remember the user's plan
- Manage tasks and notes

When a command is handled by the computer action system,
do not pretend that you performed something you did not perform.

Keep normal answers reasonably short unless the user asks
for a detailed explanation.
"""


# ============================================================
# GROQ AI
# ============================================================

def ask_groq(message):

    if not groq_client:

        return None

    try:

        response = groq_client.chat.completions.create(

            model=GROQ_MODEL,

            messages=[
                {
                    "role": "system",
                    "content": LEO_SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": message
                }
            ],

            temperature=0.4,

            max_tokens=700
        )

        answer = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

        print(
            "LEO: Groq answered."
        )

        return answer

    except Exception as error:

        print(
            f"LEO: Groq error: {error}"
        )

        return None


# ============================================================
# QWEN AI
# ============================================================

def ask_qwen(message):

    payload = {

        "model": OLLAMA_MODEL,

        "messages": [

            {
                "role": "system",
                "content": LEO_SYSTEM_PROMPT
            },

            {
                "role": "user",
                "content": message
            }

        ],

        "stream": False
    }

    try:

        request = urllib.request.Request(

            OLLAMA_URL,

            data=json.dumps(
                payload
            ).encode("utf-8"),

            headers={
                "Content-Type":
                    "application/json"
            },

            method="POST"
        )

        with urllib.request.urlopen(
            request,
            timeout=60
        ) as response:

            data = json.loads(
                response
                .read()
                .decode(
                    "utf-8",
                    errors="ignore"
                )
            )

        answer = (
            data
            .get("message", {})
            .get("content", "")
            .strip()
        )

        if answer:

            print(
                "LEO: Qwen answered."
            )

            return answer

    except Exception as error:

        print(
            f"LEO: Qwen error: {error}"
        )

    return None


# ============================================================
# AI ROUTER
# ============================================================

def ask_ai(message):

    answer = ask_groq(
        message
    )

    if answer:

        return answer

    print(
        "LEO: Groq unavailable. "
        "Trying Qwen..."
    )

    answer = ask_qwen(
        message
    )

    if answer:

        return answer

    return (
        "I'm sorry, but my AI systems "
        "are currently unavailable."
    )


# ============================================================
# CALCULATOR
# ============================================================

def calculate(expression):

    expression = expression.strip()

    if not expression:

        return (
            "What calculation should I perform?"
        )

    expression = expression.lower()

    replacements = {

        "to the power of": "**",

        "multiplied by": "*",

        "divided by": "/",

        "plus": "+",

        "minus": "-",

        "times": "*",

        "over": "/",

        "modulo": "%",

        "mod": "%",

        "power": "**"
    }

    for word, symbol in replacements.items():

        expression = expression.replace(
            word,
            symbol
        )

    expression = expression.replace(
        "×",
        "*"
    )

    expression = expression.replace(
        "÷",
        "/"
    )

    expression = expression.replace(
        "^",
        "**"
    )

    expression = expression.replace(
        "what is",
        ""
    )

    expression = expression.strip()

    allowed = set(
        "0123456789+-*/().% "
    )

    if not all(
        character in allowed
        for character in expression
    ):

        return (
            "I can only calculate "
            "standard mathematical expressions."
        )

    try:

        result = eval(
            expression,
            {
                "__builtins__": {}
            },
            {}
        )

        if isinstance(
            result,
            float
        ):

            if result.is_integer():

                result = int(
                    result
                )

            else:

                result = round(
                    result,
                    10
                )

        return (
            f"The answer is {result}."
        )

    except Exception:

        return (
            "I couldn't calculate that expression."
        )


# ============================================================
# PLAN MEMORY
# ============================================================

def format_plan():

    plan = get_plan()

    if not plan:

        return (
            "You don't have anything saved "
            "in your plan yet."
        )

    lines = [
        "Here is your current plan:"
    ]

    for index, item in enumerate(
        plan,
        start=1
    ):

        lines.append(
            f"{index}. {item}"
        )

    return "\n".join(
        lines
    )


def handle_plan_command(message):

    lower = message.lower().strip()

    # --------------------------------------------------------
    # SHOW PLAN
    # --------------------------------------------------------

    show_phrases = [

        "what is my plan",

        "what's my plan",

        "show my plan",

        "show me my plan",

        "my plan",

        "what is our plan",

        "what's our plan",

        "remind me what my plan is",

        "remind me of my plan",

        "remind me what our plan is"
    ]

    if lower in show_phrases:

        return format_plan()

    # --------------------------------------------------------
    # CLEAR PLAN
    # --------------------------------------------------------

    clear_phrases = [

        "clear my plan",

        "delete my plan",

        "remove my plan",

        "forget my plan",

        "clear the plan"
    ]

    if lower in clear_phrases:

        clear_plan()

        return (
            "Done. I cleared your saved plan."
        )

    # --------------------------------------------------------
    # ADD TO PLAN
    # --------------------------------------------------------

    add_prefixes = [

        "my plan is ",

        "our plan is ",

        "add to my plan ",

        "add this to my plan ",

        "add to the plan ",

        "remember this plan: ",

        "remember my plan: "
    ]

    for prefix in add_prefixes:

        if lower.startswith(prefix):

            item = message[
                len(prefix):
            ].strip()

            if not item:

                return (
                    "What should I add to your plan?"
                )

            add_to_plan(
                item
            )

            return (
                "Got it. I saved this to your plan: "
                f"{item}"
            )

    # --------------------------------------------------------
    # ADD PLAN ITEM
    # --------------------------------------------------------

    if (
        lower.startswith("add ")
        and " to my plan" in lower
    ):

        start = 4

        end = lower.rfind(
            " to my plan"
        )

        item = message[
            start:end
        ].strip()

        if item:

            add_to_plan(
                item
            )

            return (
                f"Added {item} to your plan."
            )

    # --------------------------------------------------------
    # REMOVE FROM PLAN
    # --------------------------------------------------------

    remove_prefixes = [

        "remove from my plan ",

        "remove from the plan ",

        "delete from my plan ",

        "take off my plan "
    ]

    for prefix in remove_prefixes:

        if lower.startswith(prefix):

            item = message[
                len(prefix):
            ].strip()

            if not item:

                return (
                    "What should I remove?"
                )

            remove_from_plan(
                item
            )

            return (
                f"Removed {item} from your plan."
            )

    return None


# ============================================================
# LEO BRAIN
# ============================================================

class LeoBrain:

    def __init__(self):

        self.actions = LeoActions()

    # ========================================================
    # THINK
    # ========================================================

    def think(self, message):

        if not message:

            return (
                "I didn't hear a command."
            )

        message = message.strip()

        if not message:

            return (
                "I didn't hear a command."
            )

        lower = message.lower().strip()

        print(
            f"LEO COMMAND: {message}"
        )

        # ====================================================
        # PLAN MEMORY
        # ====================================================

        plan_result = handle_plan_command(
            message
        )

        if plan_result:

            return plan_result

        # ====================================================
        # MATH
        # ====================================================

        math_prefixes = [

            "calculate ",

            "what is ",

            "what's ",

            "solve "
        ]

        for prefix in math_prefixes:

            if lower.startswith(prefix):

                expression = message[
                    len(prefix):
                ].strip()

                has_numbers = any(
                    character.isdigit()
                    for character in expression
                )

                has_math_word = any(

                    word in lower

                    for word in [

                        "times",

                        "plus",

                        "minus",

                        "divided",

                        "multiplied",

                        "calculate",

                        "percent"
                    ]
                )

                has_math_symbol = any(

                    symbol in expression

                    for symbol in [

                        "+",

                        "-",

                        "*",

                        "/",

                        "%"
                    ]
                )

                if (
                    has_numbers
                    and (
                        has_math_word
                        or has_math_symbol
                    )
                ):

                    return calculate(
                        expression
                    )

        # ----------------------------------------------------
        # DIRECT ARITHMETIC
        # ----------------------------------------------------

        if (

            any(
                character.isdigit()
                for character in message
            )

            and

            any(
                symbol in message

                for symbol in [

                    "+",

                    "-",

                    "*",

                    "/",

                    "%"
                ]
            )
        ):

            return calculate(
                message
            )

        # ====================================================
        # CLOSE APPLICATION
        # ====================================================

        close_prefixes = [

            "close ",

            "exit ",

            "quit "
        ]

        for prefix in close_prefixes:

            if lower.startswith(prefix):

                target = message[
                    len(prefix):
                ].strip()

                if target:

                    return self.actions.close(
                        target
                    )

        # ====================================================
        # TELEGRAM MESSAGE
        # ====================================================

        telegram_match = re.match(

            r"^(?:send|message)\s+(.+?)\s+"
            r"(?:on telegram|via telegram)$",

            message,

            re.IGNORECASE
        )

        if telegram_match:

            target = telegram_match.group(
                1
            ).strip()

            return (
                self.actions
                .prepare_telegram_message(
                    "Telegram",
                    target
                )
            )

        # ====================================================
        # OPEN TELEGRAM
        # ====================================================

        if lower in [

            "open telegram",

            "start telegram",

            "launch telegram"
        ]:

            return (
                self.actions
                .open_telegram()
            )

        # ====================================================
        # EMAIL
        # ====================================================

        if lower in [

            "open email",

            "open gmail",

            "check email",

            "check my email"
        ]:

            return (
                self.actions
                .open_email()
            )

        # ====================================================
        # YOUTUBE
        # ====================================================

        youtube_prefixes = [

            "search youtube for ",

            "search youtube ",

            "youtube search "
        ]

        for prefix in youtube_prefixes:

            if lower.startswith(prefix):

                query = message[
                    len(prefix):
                ].strip()

                return (
                    self.actions
                    .search_youtube(
                        query
                    )
                )

        # ====================================================
        # OPEN APPLICATION / WEBSITE
        # ====================================================

        if lower.startswith(
            "open "
        ):

            target = message[
                5:
            ].strip()

            if target:

                return self.actions.open(
                    target
                )

        # ====================================================
        # GOOGLE SEARCH
        # ====================================================

        search_prefixes = [

            "search for ",

            "search ",

            "google ",

            "look up "
        ]

        for prefix in search_prefixes:

            if lower.startswith(prefix):

                query = message[
                    len(prefix):
                ].strip()

                if query:

                    return (
                        self.actions.search(
                            query
                        )
                    )

        # ====================================================
        # FILE EXPLORER
        # ====================================================

        if lower in [

            "open file explorer",

            "open explorer",

            "open files",

            "open my files"
        ]:

            return self.actions.open(
                "file explorer"
            )

        # ====================================================
        # DOWNLOADS
        # ====================================================

        if lower in [

            "open downloads",

            "show downloads",

            "go to downloads"
        ]:

            return (
                self.actions.open_downloads()
            )

        # ====================================================
        # DOCUMENTS
        # ====================================================

        if lower in [

            "open documents",

            "show documents",

            "go to documents"
        ]:

            return (
                self.actions.open_documents()
            )

        # ====================================================
        # HOME
        # ====================================================

        if lower in [

            "open home",

            "open home folder",

            "open my home folder"
        ]:

            return (
                self.actions.open_home()
            )

        # ====================================================
        # WEB INFORMATION
        # ====================================================

        question_prefixes = [

            "what is ",

            "what are ",

            "who is ",

            "who was ",

            "where is ",

            "when was ",

            "how does ",

            "how do ",

            "tell me about ",

            "explain "
        ]

        if any(

            lower.startswith(prefix)

            for prefix in question_prefixes
        ):

            return (
                self.actions
                .answer_from_web(
                    message
                )
            )

        # ====================================================
        # IDENTITY
        # ====================================================

        if lower in [

            "who are you",

            "what are you",

            "what is your name"
        ]:

            return (
                "I am LEO, your personal "
                "desktop AI assistant."
            )

        # ====================================================
        # CAPABILITIES
        # ====================================================

        if lower in [

            "what can you do",

            "what do you do",

            "help"
        ]:

            return (
                "I can open and close apps, "
                "search the web and YouTube, "
                "answer questions, calculate, "
                "open files and folders, "
                "work with Telegram and email, "
                "and remember your plans."
            )

        # ====================================================
        # BASIC CONVERSATION
        # ====================================================

        if lower in [

            "hello",

            "hi",

            "hey",

            "hey leo",

            "hello leo",

            "good morning",

            "good afternoon",

            "good evening"
        ]:

            return ask_ai(
                message
            )

        # ====================================================
        # AI FALLBACK
        # ====================================================

        return ask_ai(
            message
        )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    brain = LeoBrain()

    print(
        brain.think(
            "hello"
        )
    )

    print(
        brain.think(
            "open calculator"
        )
    )