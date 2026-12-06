from core.brain import LeoBrain
from voice.listener import LeoListener
from voice.speaker import LeoSpeaker

import time


class Leo:
    """
    Main LEO controller.

    Responsibilities:
    - Wake-word handling
    - Conversation mode
    - Voice input/output coordination
    - Duplicate command protection
    - Telegram confirmation
    - Passing commands to LeoBrain
    - Main-loop error recovery
    """

    def __init__(self):

        # ====================================================
        # CORE COMPONENTS
        # ====================================================

        self.brain = LeoBrain()
        self.listener = LeoListener()
        self.speaker = LeoSpeaker()

        # Prevent LEO from listening to itself while speaking.
        self.is_speaking = False

        # ====================================================
        # DUPLICATE COMMAND PROTECTION
        # ====================================================

        self.last_command = ""
        self.last_command_time = 0.0

        self.duplicate_cooldown = 3.0

        # ====================================================
        # CONVERSATION MODE
        # ====================================================

        self.conversation_mode = False

        # After LEO answers, keep conversation mode active
        # for this many seconds.
        self.conversation_timeout = 30.0

        self.last_response_time = 0.0

        # ====================================================
        # TELEGRAM
        # ====================================================

        self.waiting_for_confirmation = False

        # ====================================================
        # WAKE WORDS
        # ====================================================

        self.wake_words = (
            "hey leo",
            "okay leo",
            "ok leo",
            "leo",
        )

    # ========================================================
    # WAKE WORD
    # ========================================================

    def remove_wake_word(self, text):
        """
        Checks whether the beginning of the text contains
        one of LEO's wake words.

        Returns:
            None -> no wake word detected
            ""   -> wake word only
            text -> wake word + command
        """

        if not text:
            return None

        text = str(text).strip()

        if not text:
            return None

        lower_text = text.lower()

        for wake_word in self.wake_words:

            # Exact wake word.
            if lower_text == wake_word:
                return ""

            # Wake word followed by punctuation or whitespace.
            if lower_text.startswith(wake_word):

                remaining = text[len(wake_word):]

                # Do not accept things such as:
                # "leonardo"
                # as the wake word "leo".
                if remaining and remaining[0].isalnum():
                    continue

                command = remaining.strip()

                command = command.lstrip(",.!? ")

                return command

        return None

    # ========================================================
    # SPEAK
    # ========================================================

    def speak(self, text):
        """
        Makes LEO speak while preventing the microphone
        from listening to LEO's own voice.
        """

        if text is None:
            return

        text = str(text).strip()

        if not text:
            return

        self.is_speaking = True

        try:

            self.speaker.speak(text)

        except Exception as error:

            print(
                f"LEO speech error: {error}"
            )

        finally:

            self.is_speaking = False

            # Small microphone settling delay.
            time.sleep(0.3)

    # ========================================================
    # DUPLICATE CHECK
    # ========================================================

    def is_duplicate(self, command):
        """
        Prevents the same command from being processed
        repeatedly within the cooldown period.
        """

        if not command:
            return False

        command_clean = str(command).strip().lower()

        if not command_clean:
            return False

        now = time.time()

        last_clean = self.last_command.strip().lower()

        if (
            command_clean == last_clean
            and
            now - self.last_command_time
            < self.duplicate_cooldown
        ):

            print(
                "LEO ignored duplicate command."
            )

            return True

        self.last_command = command_clean
        self.last_command_time = now

        return False

    # ========================================================
    # YES / NO
    # ========================================================

    @staticmethod
    def is_yes(text):

        if not text:
            return False

        text = str(text).strip().lower()

        return text in {
            "yes",
            "yeah",
            "yep",
            "yup",
            "send it",
            "do it",
            "go ahead",
            "sure",
            "okay",
            "ok",
        }

    @staticmethod
    def is_no(text):

        if not text:
            return False

        text = str(text).strip().lower()

        return text in {
            "no",
            "nope",
            "don't",
            "do not",
            "cancel",
            "cancel it",
            "stop",
        }

    # ========================================================
    # TELEGRAM COMMAND DETECTION
    # ========================================================

    @staticmethod
    def is_telegram_command(command):
        """
        Determines whether a command may involve Telegram.
        """

        if not command:
            return False

        command_lower = str(command).strip().lower()

        return (
            command_lower.startswith("message ")
            or
            command_lower.startswith("text ")
            or
            command_lower.startswith("send ")
            or
            command_lower.startswith("open telegram")
        )

    # ========================================================
    # TELEGRAM CONFIRMATION
    # ========================================================

    def handle_confirmation(self):
        """
        Asks the user for confirmation before sending
        a prepared Telegram message.
        """

        self.waiting_for_confirmation = True

        self.speak(
            "Should I send it?"
        )

        while self.waiting_for_confirmation:

            try:

                answer = self.listener.listen()

            except Exception as error:

                print(
                    f"LEO confirmation listening error: {error}"
                )

                self.speak(
                    "I couldn't hear you. Please say yes or no."
                )

                time.sleep(0.5)

                continue

            if not answer:
                continue

            answer = str(answer).strip()

            if not answer:
                continue

            print(
                f"CONFIRMATION: {answer}"
            )

            # ------------------------------------------------
            # YES
            # ------------------------------------------------

            if self.is_yes(answer):

                try:

                    from pc.communication.telegram import (
                        send_message
                    )

                    result = send_message()

                except Exception as error:

                    print(
                        f"Telegram send error: {error}"
                    )

                    result = (
                        "I couldn't send the Telegram message."
                    )

                self.waiting_for_confirmation = False

                self.speak(result)

                return

            # ------------------------------------------------
            # NO
            # ------------------------------------------------

            if self.is_no(answer):

                self.waiting_for_confirmation = False

                self.speak(
                    "Okay. I won't send it."
                )

                return

            # ------------------------------------------------
            # UNKNOWN ANSWER
            # ------------------------------------------------

            self.speak(
                "Please say yes or no."
            )

    # ========================================================
    # PROCESS COMMAND
    # ========================================================

    def process_command(self, command):
        """
        Sends a user command to LeoBrain and handles
        the resulting response.
        """

        if not command:
            return

        command = str(command).strip()

        if not command:
            return

        print()
        print(
            "================================"
        )
        print(
            f"COMMAND: {command}"
        )
        print(
            "================================"
        )

        # ----------------------------------------------------
        # DUPLICATE PROTECTION
        # ----------------------------------------------------

        if self.is_duplicate(command):
            return

        # ----------------------------------------------------
        # AI BRAIN
        # ----------------------------------------------------

        try:

            response = self.brain.think(
                command
            )

        except Exception as error:

            print(
                f"LEO brain error: {error}"
            )

            response = (
                "I encountered an error "
                "while processing that."
            )

        # ----------------------------------------------------
        # EMPTY RESPONSE PROTECTION
        # ----------------------------------------------------

        if response is None:

            response = (
                "I couldn't come up with an answer."
            )

        response = str(response).strip()

        if not response:

            response = (
                "I couldn't come up with an answer."
            )

        # ----------------------------------------------------
        # DISPLAY RESPONSE
        # ----------------------------------------------------

        print()
        print(
            f"RESPONSE: {response}"
        )

        # ----------------------------------------------------
        # SPEAK RESPONSE
        # ----------------------------------------------------

        self.speak(response)

        # ----------------------------------------------------
        # CONVERSATION MODE
        # ----------------------------------------------------

        self.conversation_mode = True

        self.last_response_time = time.time()

        # ----------------------------------------------------
        # TELEGRAM CONFIRMATION
        # ----------------------------------------------------

        if (
            self.is_telegram_command(command)
            and
            "typed the message"
            in response.lower()
        ):

            self.handle_confirmation()

            self.conversation_mode = True

            self.last_response_time = time.time()

    # ========================================================
    # LISTEN FOR COMMAND
    # ========================================================

    def listen_for_command(self):
        """
        Waits until the listener returns usable speech.

        Listener errors are handled here so that one
        microphone error does not kill LEO.
        """

        while True:

            try:

                heard = self.listener.listen()

            except Exception as error:

                print(
                    f"LEO listening error: {error}"
                )

                time.sleep(0.5)

                continue

            if not heard:
                continue

            heard = str(heard).strip()

            if not heard:
                continue

            print(
                f"HEARD: {heard}"
            )

            return heard

    # ========================================================
    # START CONVERSATION MODE
    # ========================================================

    def start_conversation_mode(self):

        self.conversation_mode = True

        self.last_response_time = time.time()

    # ========================================================
    # STOP CONVERSATION MODE
    # ========================================================

    def stop_conversation_mode(self):

        if not self.conversation_mode:
            return

        self.conversation_mode = False

        print()
        print(
            "LEO conversation mode ended."
        )
        print(
            "Say 'Leo' to wake me again."
        )
        print()

    # ========================================================
    # CHECK CONVERSATION TIMEOUT
    # ========================================================

    def check_conversation_timeout(self):
        """
        Ends conversation mode after the configured timeout.
        """

        if not self.conversation_mode:
            return

        elapsed = (
            time.time()
            - self.last_response_time
        )

        if elapsed >= self.conversation_timeout:

            self.stop_conversation_mode()

    # ========================================================
    # HANDLE CONVERSATION MODE
    # ========================================================

    def handle_conversation_command(self, heard):
        """
        Handles speech while LEO is already awake.
        """

        if not heard:
            return

        heard = str(heard).strip()

        if not heard:
            return

        # By default, conversation mode does not require
        # the user to say "Leo" again.
        command = heard

        # Allow the user to say "Leo" naturally.
        wake_command = self.remove_wake_word(
            heard
        )

        if wake_command is not None:

            command = wake_command

            # User only said "Leo".
            if command == "":

                self.speak(
                    "Yes, how can I help?"
                )

                self.last_response_time = time.time()

                return

        if command:

            self.process_command(
                command
            )

    # ========================================================
    # HANDLE NORMAL MODE
    # ========================================================

    def handle_normal_command(self, heard):
        """
        Handles speech while LEO is waiting for its
        wake word.
        """

        if not heard:
            return

        command = self.remove_wake_word(
            heard
        )

        # ----------------------------------------------------
        # NO WAKE WORD
        # ----------------------------------------------------

        if command is None:

            print(
                "LEO is waiting for the wake word..."
            )

            return

        # ----------------------------------------------------
        # ONLY "LEO"
        # ----------------------------------------------------

        if command == "":

            self.speak(
                "Yes, how can I help?"
            )

            self.start_conversation_mode()

            return

        # ----------------------------------------------------
        # WAKE WORD + COMMAND
        # ----------------------------------------------------

        self.process_command(
            command
        )

    # ========================================================
    # MAIN LOOP
    # ========================================================

    def run(self):

        print()
        print(
            "========================================"
        )
        print(
            "              LEO ONLINE"
        )
        print(
            "========================================"
        )
        print(
            "Say 'Leo' to wake me."
        )
        print(
            "After waking, you can talk normally."
        )
        print(
            "Conversation mode lasts 30 seconds."
        )
        print(
            "========================================"
        )
        print()

        while True:

            try:

                # =================================================
                # NEVER LISTEN WHILE SPEAKING
                # =================================================

                if self.is_speaking:

                    time.sleep(0.1)

                    continue

                # =================================================
                # CONVERSATION TIMEOUT
                # =================================================

                self.check_conversation_timeout()

                # =================================================
                # LISTEN
                # =================================================

                heard = self.listen_for_command()

                if not heard:
                    continue

                # =================================================
                # CONVERSATION MODE
                # =================================================

                if self.conversation_mode:

                    self.handle_conversation_command(
                        heard
                    )

                    continue

                # =================================================
                # NORMAL MODE
                # =================================================

                self.handle_normal_command(
                    heard
                )

            # =====================================================
            # MANUAL SHUTDOWN
            # =====================================================

            except KeyboardInterrupt:

                print()
                print(
                    "LEO shutting down..."
                )
                print(
                    "Goodbye."
                )

                break

            # =====================================================
            # MAIN LOOP RECOVERY
            # =====================================================

            except Exception as error:

                print()
                print(
                    f"LEO main loop error: {error}"
                )
                print(
                    "LEO is recovering..."
                )
                print()

                time.sleep(1)


# ============================================================
# START LEO
# ============================================================

def main():

    leo = Leo()

    leo.run()


if __name__ == "__main__":

    main()

