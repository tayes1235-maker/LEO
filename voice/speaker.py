import pyttsx3
import time
import re


class LeoSpeaker:

    def __init__(self):

        self.rate = 175
        self.volume = 1.0

        print("LEO speaker initialized.")

    # ========================================================
    # CHEMISTRY EQUATION SPEECH
    # ========================================================

    def clean_chemistry_for_speech(self, text):

        if not text:
            return ""

        # ----------------------------------------------------
        # Normalize Unicode subscripts
        # ----------------------------------------------------

        subscript_map = str.maketrans({
            "₀": "0",
            "₁": "1",
            "₂": "2",
            "₃": "3",
            "₄": "4",
            "₅": "5",
            "₆": "6",
            "₇": "7",
            "₈": "8",
            "₉": "9",
        })

        text = text.translate(subscript_map)

        # ----------------------------------------------------
        # Detect chemical equations
        # ----------------------------------------------------

        chemistry_replacements = {

            # Water
            "2H2O": "2 water molecules",
            "H2O": "water",

            # Hydrogen
            "2H2": "2 hydrogen molecules",
            "H2": "hydrogen",

            # Oxygen
            "2O2": "2 oxygen molecules",
            "O2": "oxygen",

            # Carbon dioxide
            "6CO2": "6 carbon dioxide molecules",
            "CO2": "carbon dioxide",

            # Glucose
            "C6H12O6": "glucose",

            # Other common substances
            "N2": "nitrogen",
            "2N2": "2 nitrogen molecules",

            "CH4": "methane",
            "NH3": "ammonia",
        }

        # ----------------------------------------------------
        # Replace longer formulas first
        # ----------------------------------------------------

        for formula, spoken in sorted(
            chemistry_replacements.items(),
            key=lambda item: len(item[0]),
            reverse=True
        ):

            pattern = (
                r"(?<![A-Za-z0-9])"
                + re.escape(formula)
                + r"(?![A-Za-z0-9])"
            )

            text = re.sub(
                pattern,
                spoken,
                text
            )

        # ----------------------------------------------------
        # Handle chemical equation arrow
        # ----------------------------------------------------

        arrow_replacements = {
            "→": " gives us ",
            "➜": " gives us ",
            "➡": " gives us ",
            "⇒": " gives us ",
            "⟶": " gives us ",
        }

        for symbol, replacement in arrow_replacements.items():

            text = text.replace(
                symbol,
                replacement
            )

        return text

    # ========================================================
    # CLEAN TEXT FOR SPEECH
    # ========================================================

    def clean_for_speech(self, text):

        if not text:
            return ""

        text = str(text)

        # ----------------------------------------------------
        # Chemistry conversion
        # ----------------------------------------------------

        text = self.clean_chemistry_for_speech(
            text
        )

        # ----------------------------------------------------
        # Convert common symbols into spoken words
        # ----------------------------------------------------

        replacements = {

            "←": " from ",
            "↔": " and ",

            "×": " times ",
            "÷": " divided by ",

            "±": " plus or minus ",
            "≈": " approximately ",
            "≠": " not equal to ",
            "≤": " less than or equal to ",
            "≥": " greater than or equal to ",

            "=": " equals ",
            "+": " plus ",
        }

        for symbol, replacement in replacements.items():

            text = text.replace(
                symbol,
                replacement
            )

        # ----------------------------------------------------
        # Remove emojis
        # ----------------------------------------------------

        emoji_pattern = re.compile(
            "["
            "\U0001F000-\U0001FAFF"
            "\U00002600-\U000027BF"
            "\U0001F1E6-\U0001F1FF"
            "]+",
            flags=re.UNICODE
        )

        text = emoji_pattern.sub(
            " ",
            text
        )

        # ----------------------------------------------------
        # Remove emoji variation selectors
        # ----------------------------------------------------

        text = re.sub(
            r"[\uFE0E\uFE0F]",
            "",
            text
        )

        # ----------------------------------------------------
        # Remove zero-width characters
        # ----------------------------------------------------

        text = re.sub(
            r"[\u200B-\u200D\u2060]",
            "",
            text
        )

        # ----------------------------------------------------
        # Clean repeated spaces
        # ----------------------------------------------------

        text = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        return text

    # ========================================================
    # CREATE VOICE ENGINE
    # ========================================================

    def create_engine(self):

        engine = pyttsx3.init()

        engine.setProperty(
            "rate",
            self.rate
        )

        engine.setProperty(
            "volume",
            self.volume
        )

        try:

            voices = engine.getProperty(
                "voices"
            )

            selected_voice = None

            for voice in voices:

                name = (
                    getattr(
                        voice,
                        "name",
                        ""
                    )
                    or ""
                ).lower()

                languages = str(
                    getattr(
                        voice,
                        "languages",
                        ""
                    )
                ).lower()

                if (
                    "english" in name
                    or "en_" in languages
                    or "en-" in languages
                ):

                    selected_voice = voice
                    break

            if selected_voice:

                engine.setProperty(
                    "voice",
                    selected_voice.id
                )

                print(
                    f"LEO voice: "
                    f"{selected_voice.name}"
                )

        except Exception as error:

            print(
                f"Voice selection error: "
                f"{error}"
            )

        return engine

    # ========================================================
    # SPEAK
    # ========================================================

    def speak(self, text):

        if not text:
            return

        text = str(text).strip()

        if not text:
            return

        # ----------------------------------------------------
        # Keep original response unchanged for the screen
        # ----------------------------------------------------

        print(
            f"LEO says: {text}"
        )

        # ----------------------------------------------------
        # Create separate speech version
        # ----------------------------------------------------

        speech_text = self.clean_for_speech(
            text
        )

        # ----------------------------------------------------
        # Extra emoji cleanup for Windows TTS
        # ----------------------------------------------------

        speech_text = re.sub(
            r"[\U0001F000-\U0001FAFF"
            r"\u2600-\u27BF"
            r"\uFE0E\uFE0F]+",
            " ",
            speech_text
        )

        speech_text = re.sub(
            r"\s+",
            " ",
            speech_text
        ).strip()

        if not speech_text:
            return

        print(
            f"LEO speech text: {speech_text}"
        )

        engine = None

        try:

            engine = self.create_engine()

            engine.say(
                speech_text
            )

            engine.runAndWait()

            engine.stop()

            del engine

            time.sleep(0.5)

        except Exception as error:

            print(
                f"Speech error: "
                f"{error}"
            )

            try:

                if engine:
                    engine.stop()

            except Exception:
                pass

    # ========================================================
    # STOP
    # ========================================================

    def stop(self):
        pass

    # ========================================================
    # SPEECH RATE
    # ========================================================

    def set_rate(self, rate):

        try:

            self.rate = int(rate)

        except Exception as error:

            print(
                f"Could not change speech rate: "
                f"{error}"
            )

    # ========================================================
    # SPEECH VOLUME
    # ========================================================

    def set_volume(self, volume):

        try:

            self.volume = max(
                0.0,
                min(
                    1.0,
                    float(volume)
                )
            )

        except Exception as error:

            print(
                f"Could not change speech volume: "
                f"{error}"
            )