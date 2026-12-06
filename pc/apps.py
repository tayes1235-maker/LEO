import os
import subprocess
import webbrowser
from urllib.parse import quote


# ============================================================
# WEBSITE
# ============================================================

def open_website(address):
    address = address.strip()

    if not address:
        return "Which website should I open?"

    if address.startswith("www."):
        address = "https://" + address

    elif not address.startswith(("http://", "https://")):
        address = "https://" + address

    try:
        webbrowser.open(address)
        return f"Opening {address}."

    except Exception as error:
        return f"I couldn't open the website: {error}"


# ============================================================
# GOOGLE SEARCH
# ============================================================

def search_web(query):
    query = query.strip()

    if not query:
        return "What should I search for?"

    url = "https://www.google.com/search?q=" + quote(query)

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
        return open_website("youtube.com")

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
# FIND WINDOWS APPLICATION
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

    # --------------------------------------------------------
    # 1. Windows Start Menu
    # --------------------------------------------------------

    try:

        safe_name = search_name.replace("'", "''")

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

    # --------------------------------------------------------
    # 2. Windows PATH
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # 3. Common program folders
    # --------------------------------------------------------

    folders = [
        os.environ.get("PROGRAMFILES"),
        os.environ.get("PROGRAMFILES(X86)"),
        os.environ.get("LOCALAPPDATA")
    ]

    search_terms = [
        original_name.lower(),
        search_name.lower()
    ]

    for folder in folders:

        if not folder:
            continue

        if not os.path.exists(folder):
            continue

        try:

            for root, directories, files in os.walk(folder):

                for file in files:

                    if not file.lower().endswith(".exe"):
                        continue

                    filename = file.lower()

                    for term in search_terms:

                        clean_term = (
                            term
                            .replace(" ", "")
                            .replace("-", "")
                        )

                        clean_filename = (
                            filename
                            .replace(" ", "")
                            .replace("-", "")
                        )

                        if clean_term in clean_filename:

                            return (
                                "path",
                                os.path.join(root, file)
                            )

        except (PermissionError, OSError):
            continue

    return None


# ============================================================
# OPEN WINDOWS APPLICATION
# ============================================================

def open_application(app_name):

    app_name = app_name.strip()

    if not app_name:
        return "What should I open?"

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

        "file explorer": "explorer.exe",
        "explorer": "explorer.exe",

        "task manager": "Taskmgr.exe",
    }

    process_name = aliases.get(
        app_name.lower()
    )

    # --------------------------------------------------------
    # Try alias first
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Try matching process names automatically
    # --------------------------------------------------------

    try:

        powershell_command = f"""
$processes = Get-Process | Where-Object {{
    $_.ProcessName -like '*{app_name}*'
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

    return f"I couldn't find a running app called {app_name}."


# ============================================================
# OPEN FILE OR FOLDER
# ============================================================

def open_path(path):

    path = os.path.expanduser(path.strip())

    if not path:

        return "Which file or folder should I open?"

    try:

        os.startfile(path)

        return f"Opening {path}."

    except Exception as error:

        return f"I couldn't open {path}: {error}"