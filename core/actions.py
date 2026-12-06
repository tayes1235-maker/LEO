import os
import subprocess
import webbrowser
import json
from urllib.parse import quote
from urllib.request import Request, urlopen


# ============================================================
# WEBSITE ALIASES
# ============================================================

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "chatgpt": "https://chatgpt.com",
    "chat gpt": "https://chatgpt.com",
    "gmail": "https://mail.google.com",
    "email": "https://mail.google.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "tiktok": "https://www.tiktok.com",
    "github": "https://github.com",
    "telegram": "https://web.telegram.org/",
}


# ============================================================
# OPEN WEBSITE
# ============================================================

def open_website(address):

    address = address.strip().lower()

    if address in WEBSITES:
        url = WEBSITES[address]

    elif address.startswith("www."):
        url = "https://" + address

    elif address.startswith(("http://", "https://")):
        url = address

    else:
        url = "https://" + address

    try:
        webbrowser.open(url)
        return f"Opening {address}."

    except Exception as error:
        return f"I couldn't open {address}: {error}"


# ============================================================
# GOOGLE SEARCH
# ============================================================

def search_web(query):

    query = query.strip()

    if not query:
        return "What should I search for?"

    url = (
        "https://www.google.com/search?q="
        + quote(query)
    )

    try:
        webbrowser.open(url)
        return f"Searching for {query}."

    except Exception as error:
        return f"I couldn't perform the search: {error}"


# ============================================================
# YOUTUBE SEARCH
# ============================================================

def search_youtube(query):

    query = query.strip()

    if not query:
        return open_website("youtube")

    url = (
        "https://www.youtube.com/results?search_query="
        + quote(query)
    )

    try:
        webbrowser.open(url)
        return f"Opening YouTube search results for {query}."

    except Exception as error:
        return f"I couldn't search YouTube: {error}"


# ============================================================
# WEB ANSWER
# ============================================================

def answer_from_web(question):

    question = question.strip()

    if not question:
        return "What would you like to know?"

    search_question = question

    prefixes = [
        "what is ",
        "what are ",
        "what does ",
        "who is ",
        "who was ",
        "where is ",
        "when was ",
        "how does ",
        "how do ",
        "tell me about ",
        "explain "
    ]

    lower_question = question.lower()

    for prefix in prefixes:

        if lower_question.startswith(prefix):

            search_question = question[
                len(prefix):
            ].strip()

            break

    try:

        url = (
            "https://en.wikipedia.org/api/rest_v1/page/summary/"
            + quote(
                search_question.replace(
                    " ",
                    "_"
                )
            )
        )

        request = Request(
            url,
            headers={
                "User-Agent": "LEO-Assistant/1.0"
            }
        )

        with urlopen(
            request,
            timeout=10
        ) as response:

            data = json.loads(
                response.read().decode(
                    "utf-8",
                    errors="ignore"
                )
            )

        extract = data.get(
            "extract",
            ""
        )

        title = data.get(
            "title",
            search_question
        )

        if extract:

            if len(extract) > 900:

                extract = extract[:900]

                last_space = extract.rfind(" ")

                if last_space > 0:
                    extract = extract[:last_space]

                extract += "."

            return (
                f"According to the information I found "
                f"about {title}: {extract}"
            )

    except Exception:
        pass

    url = (
        "https://www.google.com/search?q="
        + quote(question)
    )

    try:

        webbrowser.open(url)

        return (
            "I couldn't retrieve a direct answer, "
            "so I opened the search results for you."
        )

    except Exception:

        return (
            "I couldn't find an answer to that question."
        )


# ============================================================
# WINDOWS APP FINDER
# ============================================================

def find_application(app_name):

    original_name = app_name.strip()

    if not original_name:
        return None

    aliases = {

        "vs code": "Visual Studio Code",
        "vscode": "Visual Studio Code",
        "visual studio code": "Visual Studio Code",

        "chrome": "Google Chrome",
        "google chrome": "Google Chrome",

        "edge": "Microsoft Edge",
        "microsoft edge": "Microsoft Edge",

        "notepad": "Notepad",

        "calculator": "Calculator",
        "calc": "Calculator",

        "paint": "Paint",

        "file explorer": "File Explorer",
        "explorer": "File Explorer",
    }

    search_name = aliases.get(
        original_name.lower(),
        original_name
    )

    try:

        safe_name = search_name.replace(
            "'",
            "''"
        )

        powershell_command = f"""
$apps = Get-StartApps
$app = $apps | Where-Object {{
    $_.Name -like '*{safe_name}*'
}} | Select-Object -First 1

if ($app) {{
    Write-Output $app.AppID
}}
"""

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                powershell_command
            ],
            capture_output=True,
            text=True,
            timeout=10
        )

        app_id = result.stdout.strip()

        if app_id:

            return (
                "startapp",
                app_id
            )

    except Exception:
        pass

    possible_names = [
        original_name,
        search_name,
        original_name + ".exe",
        search_name + ".exe"
    ]

    for name in possible_names:

        try:

            result = subprocess.run(
                [
                    "where.exe",
                    name
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:

                output = result.stdout.strip()

                if output:

                    path = output.splitlines()[0]

                    return (
                        "path",
                        path
                    )

        except Exception:
            pass

    return None


# ============================================================
# OPEN WINDOWS APPLICATION OR WEBSITE
# ============================================================

def open_application(app_name):

    app_name = app_name.strip()

    if not app_name:
        return "What should I open?"

    if app_name.lower() in WEBSITES:

        return open_website(app_name)

    application = find_application(app_name)

    if not application:

        return (
            f"I couldn't find the installed app "
            f"{app_name} on this PC."
        )

    try:

        app_type, value = application

        if app_type == "startapp":

            subprocess.Popen(
                [
                    "explorer.exe",
                    f"shell:AppsFolder\\{value}"
                ]
            )

        elif app_type == "path":

            os.startfile(value)

        return f"Opening {app_name}."

    except Exception as error:

        return (
            f"I found {app_name}, "
            f"but couldn't open it: {error}"
        )


# ============================================================
# CLOSE WINDOWS APPLICATION
# ============================================================

def close_application(app_name):

    app_name = app_name.strip()

    if not app_name:
        return "What should I close?"

    aliases = {

        "vs code": "Code.exe",
        "vscode": "Code.exe",
        "visual studio code": "Code.exe",

        "chrome": "chrome.exe",
        "google chrome": "chrome.exe",

        "edge": "msedge.exe",
        "microsoft edge": "msedge.exe",

        "notepad": "notepad.exe",

        "calculator": "CalculatorApp.exe",

        "paint": "mspaint.exe",

        "telegram": "Telegram.exe",

        "task manager": "Taskmgr.exe",
    }

    process_name = aliases.get(
        app_name.lower()
    )

    if process_name:

        try:

            result = subprocess.run(
                [
                    "taskkill",
                    "/IM",
                    process_name,
                    "/T"
                ],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:

                return f"Closing {app_name}."

        except Exception:
            pass

    try:

        safe_name = app_name.replace(
            "'",
            "''"
        )

        powershell_command = f"""
$processes = Get-Process | Where-Object {{
    $_.ProcessName -like '*{safe_name}*'
}}

if ($processes) {{
    $processes | Stop-Process -Force
    Write-Output "closed"
}}
"""

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                powershell_command
            ],
            capture_output=True,
            text=True,
            timeout=10
        )

        if "closed" in result.stdout.lower():

            return f"Closing {app_name}."

    except Exception:
        pass

    return (
        f"I couldn't find a running app called "
        f"{app_name}."
    )


# ============================================================
# FILES / FOLDERS
# ============================================================

def open_path(path):

    path = os.path.expanduser(
        path.strip()
    )

    if not path:

        return (
            "Which file or folder should I open?"
        )

    try:

        os.startfile(path)

        return f"Opening {path}."

    except Exception as error:

        return (
            f"I couldn't open {path}: {error}"
        )


# ============================================================
# LEO ACTIONS
# ============================================================

class LeoActions:

    def open(self, target):

        return open_application(target)


    def close(self, target):

        return close_application(target)


    def open_folder(self, path):

        return open_path(path)


    def open_home(self):

        return open_path(
            os.path.expanduser("~")
        )


    def open_downloads(self):

        return open_path(
            os.path.join(
                os.path.expanduser("~"),
                "Downloads"
            )
        )


    def open_documents(self):

        return open_path(
            os.path.join(
                os.path.expanduser("~"),
                "Documents"
            )
        )


    def search(self, query):

        return search_web(query)


    def search_youtube(self, query):

        return search_youtube(query)


    def answer_from_web(self, question):

        return answer_from_web(question)


    # ========================================================
    # TELEGRAM
    # ========================================================

    def open_telegram(self):

        from pc.communication.telegram import open_telegram

        return open_telegram()


    def prepare_telegram_message(
        self,
        contact,
        message
    ):

        from pc.communication.telegram import prepare_message

        return prepare_message(
            contact,
            message
        )


    # ========================================================
    # EMAIL
    # ========================================================

    def open_email(self):

        from pc.communication.email import open_email

        return open_email()