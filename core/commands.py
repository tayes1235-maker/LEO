from pc.apps import open_application, open_website, open_path


def looks_like_website(target):
    target = target.lower().strip()

    return (
        target.startswith("http://")
        or target.startswith("https://")
        or target.startswith("www.")
        or "." in target
    )


def handle_command(message):
    message = message.strip()

    if not message:
        return None

    lower_message = message.lower()

    if lower_message.startswith("open folder "):
        path = message[len("open folder "):].strip()

        if path:
            return open_path(path)

        return "Which folder should I open?"

    if lower_message.startswith("open website "):
        address = message[len("open website "):].strip()

        if address:
            return open_website(address)

        return "Which website should I open?"

    if lower_message.startswith("open "):
        target = message[len("open "):].strip()

        if not target:
            return "What would you like me to open?"

        if looks_like_website(target):
            return open_website(target)

        return open_application(target)

    return None