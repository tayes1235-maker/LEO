import time
import subprocess
import pyautogui
import pygetwindow as gw


# ============================================================
# FIND TELEGRAM WINDOW
# ============================================================

def find_telegram_window():

    windows = gw.getAllWindows()

    for window in windows:

        title = window.title.strip()

        # Telegram can appear as:
        # Telegram (28)
        # Telegram (97)
        # Telegram (123)
        if title.startswith("Telegram ("):

            print(
                f"Telegram window found: {title}"
            )

            return window

    return None


# ============================================================
# ACTIVATE TELEGRAM
# ============================================================

def activate_telegram():

    window = find_telegram_window()

    if window is None:

        return False

    try:

        if window.isMinimized:

            window.restore()

        window.activate()

        time.sleep(1)

        return True

    except Exception as error:

        print(
            f"Telegram activation error: {error}"
        )

        return False


# ============================================================
# OPEN TELEGRAM AUTOMATICALLY
# ============================================================

def launch_telegram():

    # Check if Telegram is already open.
    if activate_telegram():

        print(
            "Telegram is already open."
        )

        return True

    try:

        print(
            "Starting Telegram..."
        )

        # Launch Telegram directly using
        # its Windows AppID.
        subprocess.Popen(
            [
                "explorer.exe",
                "shell:AppsFolder\\Telegram.TelegramDesktop"
            ]
        )

        # Wait for Telegram to start.
        for _ in range(15):

            time.sleep(1)

            if activate_telegram():

                print(
                    "Telegram opened successfully."
                )

                return True

    except Exception as error:

        print(
            f"Telegram launch error: {error}"
        )

    print(
        "Telegram could not be opened."
    )

    return False


# ============================================================
# OPEN TELEGRAM
# ============================================================

def open_telegram():

    if launch_telegram():

        return "Telegram is ready."

    return (
        "I couldn't open Telegram."
    )


# ============================================================
# FIND CONTACT
# ============================================================

def find_contact(contact_name):

    contact_name = contact_name.strip()

    if not contact_name:

        return False

    # Automatically open Telegram.
    if not launch_telegram():

        return False

    time.sleep(0.5)

    # Open Telegram search.
    pyautogui.hotkey(
        "ctrl",
        "k"
    )

    time.sleep(1)

    # Clear previous search.
    pyautogui.hotkey(
        "ctrl",
        "a"
    )

    time.sleep(0.2)

    # Type contact name.
    pyautogui.write(
        contact_name,
        interval=0.05
    )

    time.sleep(2)

    return True


# ============================================================
# SELECT CONTACT
# ============================================================

def select_contact():

    pyautogui.press(
        "down"
    )

    time.sleep(0.5)

    pyautogui.press(
        "enter"
    )

    time.sleep(2)

    return True


# ============================================================
# TYPE MESSAGE
# ============================================================

def type_message(message):

    if not message:

        return False

    pyautogui.write(
        message,
        interval=0.03
    )

    return True


# ============================================================
# PREPARE MESSAGE
# ============================================================

def prepare_message(
    contact_name,
    message
):

    if not contact_name:

        return (
            "Who should I message?"
        )

    if not message:

        return (
            "What should I say?"
        )

    print(
        f"TELEGRAM: looking for {contact_name}"
    )

    # Automatically open Telegram.
    if not find_contact(contact_name):

        return (
            "I couldn't open Telegram."
        )

    # Select the first search result.
    select_contact()

    # Type the message.
    if not type_message(message):

        return (
            "I couldn't type the message."
        )

    print(
        f"TELEGRAM: typed message to "
        f"{contact_name}"
    )

    return (
        f"I typed the message to "
        f"{contact_name}. "
        "I have NOT sent it."
    )


# ============================================================
# SEND MESSAGE
# ============================================================

def send_message():

    pyautogui.press(
        "enter"
    )

    time.sleep(1)

    return "Message sent."