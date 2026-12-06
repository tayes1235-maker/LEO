import time
import speech_recognition as sr


class LeoListener:

    def __init__(self):

        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # ====================================================
        # SPEECH SETTINGS
        # ====================================================

        self.recognizer.energy_threshold = 300

        self.recognizer.dynamic_energy_threshold = True

        # Allow longer natural pauses between sentences.
        self.recognizer.pause_threshold = 2.0

        self.recognizer.phrase_threshold = 0.3

        self.recognizer.non_speaking_duration = 0.6

        # Maximum time LEO waits for you to start speaking.
        self.listen_timeout = 6

        # Maximum length of one command.
        self.phrase_time_limit = 45

        self.is_calibrated = False

    # ========================================================
    # MICROPHONE CALIBRATION
    # ========================================================

    def calibrate(self):

        if self.is_calibrated:
            return

        print("LEO is calibrating the microphone...")

        try:

            with self.microphone as source:

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=1.5
                )

            # Prevent the microphone threshold from
            # becoming dangerously low.
            if self.recognizer.energy_threshold < 150:

                self.recognizer.energy_threshold = 150

            print("Microphone calibration complete.")

            print(
                f"Energy threshold: "
                f"{self.recognizer.energy_threshold:.0f}"
            )

            self.is_calibrated = True

        except Exception as error:

            print(
                f"Microphone calibration error: {error}"
            )

    # ========================================================
    # LISTEN
    # ========================================================

    def listen(self):

        self.calibrate()

        try:

            with self.microphone as source:

                print("LEO is listening...")

                audio = self.recognizer.listen(
                    source,
                    timeout=self.listen_timeout,
                    phrase_time_limit=self.phrase_time_limit
                )

        except sr.WaitTimeoutError:

            # Nobody started talking.
            return ""

        except OSError as error:

            print(
                f"Microphone error: {error}"
            )

            time.sleep(0.5)

            return ""

        except Exception as error:

            print(
                f"Listener error: {error}"
            )

            time.sleep(0.5)

            return ""

        # ====================================================
        # SPEECH RECOGNITION
        # ====================================================

        try:

            text = self.recognizer.recognize_google(
                audio,
                language="en-US"
            )

            text = text.strip()

            if not text:

                return ""

            print(
                f"You said: {text}"
            )

            return text

        except sr.UnknownValueError:

            print(
                "LEO couldn't understand that."
            )

            return ""

        except sr.RequestError as error:

            print(
                f"Speech recognition service error: {error}"
            )

            return ""

        except Exception as error:

            print(
                f"Speech recognition error: {error}"
            )

            return ""