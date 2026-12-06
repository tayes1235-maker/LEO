import webbrowser


def open_email():
    webbrowser.open("https://mail.google.com/")
    return "Opening email."


def prepare_reply(message):
    if not message:
        return "What should I reply?"

    return f"Reply prepared: {message}"