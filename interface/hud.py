import tkinter as tk
from tkinter import scrolledtext
import threading
import time

from core.brain import LeoBrain
from voice.speaker import LeoSpeaker
from voice.listener import LeoListener


class LeoHome:

    def __init__(self):

        # ====================================================
        # WINDOW
        # ====================================================

        self.root = tk.Tk()

        self.root.title("LEO - AI Assistant")
        self.root.geometry("1200x750")
        self.root.minsize(950, 650)

        self.root.configure(bg="#080b12")

        # ====================================================
        # LEO SYSTEM
        # ====================================================

        self.brain = LeoBrain()
        self.speaker = LeoSpeaker()
        self.listener = LeoListener()

        self.is_listening = False
        self.is_speaking = False

        # ====================================================
        # COLORS
        # ====================================================

        self.bg = "#080b12"
        self.panel = "#101520"
        self.panel2 = "#151c29"

        self.text = "#e8f0ff"
        self.muted = "#7d8aa3"

        self.accent = "#00d9ff"
        self.online = "#00ff88"
        self.warning = "#ffc400"
        self.error = "#ff3b5c"

        # ====================================================
        # HEADER
        # ====================================================

        header = tk.Frame(
            self.root,
            bg=self.bg
        )

        header.pack(
            fill="x",
            padx=30,
            pady=(20, 10)
        )

        tk.Label(
            header,
            text="LEO",
            font=("Segoe UI", 30, "bold"),
            fg=self.accent,
            bg=self.bg
        ).pack(
            side="left"
        )

        self.status_label = tk.Label(
            header,
            text="● ONLINE",
            font=("Segoe UI", 12, "bold"),
            fg=self.online,
            bg=self.bg
        )

        self.status_label.pack(
            side="right",
            pady=8
        )

        # ====================================================
        # MAIN AREA
        # ====================================================

        main = tk.Frame(
            self.root,
            bg=self.bg
        )

        main.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        # ====================================================
        # LEFT PANEL
        # ====================================================

        left = tk.Frame(
            main,
            bg=self.panel,
            width=370
        )

        left.pack(
            side="left",
            fill="y",
            padx=(0, 15)
        )

        left.pack_propagate(False)

        tk.Label(
            left,
            text="LEO CORE",
            font=("Segoe UI", 11, "bold"),
            fg=self.muted,
            bg=self.panel
        ).pack(
            pady=(20, 5)
        )

        # ====================================================
        # CORE
        # ====================================================

        self.core_canvas = tk.Canvas(
            left,
            width=280,
            height=280,
            bg=self.panel,
            highlightthickness=0
        )

        self.core_canvas.pack(
            pady=10
        )

        self.draw_core()

        self.core_status = tk.Label(
            left,
            text="SYSTEM READY",
            font=("Segoe UI", 14, "bold"),
            fg=self.online,
            bg=self.panel
        )

        self.core_status.pack(
            pady=10
        )

        # ====================================================
        # VOICE CONTROLS
        # ====================================================

        controls = tk.Frame(
            left,
            bg=self.panel
        )

        controls.pack(
            pady=15
        )

        self.talk_button = tk.Button(
            controls,
            text="🎤  TALK",
            font=("Segoe UI", 11, "bold"),
            fg=self.bg,
            bg=self.accent,
            activebackground=self.accent,
            relief="flat",
            padx=22,
            pady=10,
            command=self.start_voice
        )

        self.talk_button.pack(
            side="left",
            padx=5
        )

        self.stop_button = tk.Button(
            controls,
            text="⏹  STOP",
            font=("Segoe UI", 11, "bold"),
            fg=self.text,
            bg=self.panel2,
            activebackground=self.error,
            relief="flat",
            padx=22,
            pady=10,
            command=self.stop_speaking
        )

        self.stop_button.pack(
            side="left",
            padx=5
        )

        # ====================================================
        # ACTIVITY LOG
        # ====================================================

        tk.Label(
            left,
            text="⚡ ACTIVITY",
            font=("Segoe UI", 10, "bold"),
            fg=self.muted,
            bg=self.panel
        ).pack(
            anchor="w",
            padx=20,
            pady=(15, 5)
        )

        self.activity = scrolledtext.ScrolledText(
            left,
            height=9,
            font=("Consolas", 9),
            bg=self.panel2,
            fg=self.text,
            insertbackground=self.accent,
            relief="flat",
            wrap="word"
        )

        self.activity.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        self.activity.config(
            state="disabled"
        )

        # ====================================================
        # RIGHT PANEL
        # ====================================================

        right = tk.Frame(
            main,
            bg=self.panel
        )

        right.pack(
            side="right",
            fill="both",
            expand=True
        )

        # ====================================================
        # CONVERSATION TITLE
        # ====================================================

        tk.Label(
            right,
            text="CONVERSATION",
            font=("Segoe UI", 11, "bold"),
            fg=self.muted,
            bg=self.panel
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 8)
        )

        # ====================================================
        # CONVERSATION
        # ====================================================

        self.conversation = scrolledtext.ScrolledText(
            right,
            font=("Segoe UI", 12),
            bg=self.panel2,
            fg=self.text,
            insertbackground=self.accent,
            relief="flat",
            wrap="word"
        )

        self.conversation.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15)
        )

        self.conversation.config(
            state="disabled"
        )

        # ====================================================
        # INPUT AREA
        # ====================================================

        input_frame = tk.Frame(
            right,
            bg=self.panel
        )

        input_frame.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        self.input_box = tk.Entry(
            input_frame,
            font=("Segoe UI", 13),
            bg=self.panel2,
            fg=self.text,
            insertbackground=self.accent,
            relief="flat"
        )

        self.input_box.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=12,
            padx=(0, 10)
        )

        self.input_box.bind(
            "<Return>",
            self.send_message
        )

        self.send_button = tk.Button(
            input_frame,
            text="SEND",
            font=("Segoe UI", 11, "bold"),
            fg=self.bg,
            bg=self.accent,
            activebackground=self.accent,
            relief="flat",
            padx=25,
            pady=10,
            command=self.send_message
        )

        self.send_button.pack(
            side="right"
        )

        # ====================================================
        # FOOTER
        # ====================================================

        self.footer = tk.Label(
            self.root,
            text="LEO SYSTEM • READY",
            font=("Segoe UI", 9),
            fg=self.muted,
            bg=self.bg
        )

        self.footer.pack(
            pady=(0, 12)
        )

        # ====================================================
        # STARTUP LOG
        # ====================================================

        self.add_activity(
            "System initialized"
        )

        self.add_activity(
            "LEO brain loaded"
        )

        self.add_activity(
            "Voice system loaded"
        )

        self.add_activity(
            "HUD ready"

        )

    # ========================================================
    # DRAW CORE
    # ========================================================

    def draw_core(self):

        self.core_canvas.delete("all")

        center = 140

        self.core_canvas.create_oval(
            20,
            20,
            260,
            260,
            outline=self.accent,
            width=2
        )

        self.core_canvas.create_oval(
            40,
            40,
            240,
            240,
            outline=self.accent,
            width=2
        )

        self.core_canvas.create_oval(
            65,
            65,
            215,
            215,
            outline=self.online,
            width=3
        )

        self.core_canvas.create_oval(
            90,
            90,
            190,
            190,
            fill=self.panel2,
            outline=self.accent,
            width=3
        )

        self.core_canvas.create_text(
            center,
            center,
            text="LEO",
            fill=self.accent,
            font=("Segoe UI", 22, "bold")
        )

    # ========================================================
    # STATUS
    # ========================================================

    def set_status(
        self,
        status,
        color=None
    ):

        if color is None:
            color = self.accent

        status = status.upper()

        self.status_label.config(
            text=f"● {status}",
            fg=color
        )

        self.core_status.config(
            text=status,
            fg=color
        )

        self.footer.config(
            text=f"LEO SYSTEM • {status}"
        )

        self.root.update_idletasks()

    # ========================================================
    # ACTIVITY LOG
    # ========================================================

    def add_activity(
        self,
        message
    ):

        timestamp = time.strftime(
            "%H:%M:%S"
        )

        line = (
            f"{timestamp}  {message}\n"
        )

        self.activity.config(
            state="normal"
        )

        self.activity.insert(
            tk.END,
            line
        )

        self.activity.see(
            tk.END
        )

        self.activity.config(
            state="disabled"
        )

    # ========================================================
    # CONVERSATION
    # ========================================================

    def add_message(
        self,
        speaker,
        message
    ):

        self.conversation.config(
            state="normal"
        )

        self.conversation.insert(
            tk.END,
            f"{speaker}\n"
        )

        self.conversation.insert(
            tk.END,
            f"{message}\n\n"
        )

        self.conversation.see(
            tk.END
        )

        self.conversation.config(
            state="disabled"
        )

    # ========================================================
    # TEXT MESSAGE
    # ========================================================

    def send_message(
        self,
        event=None
    ):

        text = self.input_box.get().strip()

        if not text:
            return

        self.input_box.delete(
            0,
            tk.END
        )

        self.add_message(
            "YOU",
            text
        )

        self.add_activity(
            f"User command: {text}"
        )

        self.set_status(
            "THINKING",
            self.warning
        )

        self.send_button.config(
            state="disabled"
        )

        self.talk_button.config(
            state="disabled"
        )

        threading.Thread(
            target=self.process_message,
            args=(text,),
            daemon=True
        ).start()

    # ========================================================
    # PROCESS COMMAND
    # ========================================================

    def process_message(
        self,
        text
    ):

        self.root.after(
            0,
            self.add_activity,
            "Processing command"
        )

        try:

            response = self.brain.think(
                text
            )

            self.root.after(
                0,
                self.show_response,
                response
            )

        except Exception as error:

            self.root.after(
                0,
                self.show_error,
                error
            )

    # ========================================================
    # SHOW RESPONSE
    # ========================================================

    def show_response(
        self,
        response
    ):

        self.add_activity(
            "LEO generated response"
        )

        self.add_message(
            "LEO",
            response
        )

        self.set_status(
            "SPEAKING",
            self.accent
        )

        self.is_speaking = True

        threading.Thread(
            target=self.speak_response,
            args=(response,),
            daemon=True
        ).start()

    # ========================================================
    # SPEAK
    # ========================================================

    def speak_response(
        self,
        response
    ):

        try:

            self.speaker.speak(
                response
            )

        except Exception as error:

            self.root.after(
                0,
                self.add_activity,
                f"Speech error: {error}"
            )

        finally:

            self.root.after(
                0,
                self.finish_response
            )

    # ========================================================
    # FINISH RESPONSE
    # ========================================================

    def finish_response(self):

        self.is_speaking = False

        self.add_activity(
            "Speech complete"
        )

        self.set_status(
            "ONLINE",
            self.online
        )

        self.send_button.config(
            state="normal"
        )

        self.talk_button.config(
            state="normal"
        )

        self.input_box.focus_set()

    # ========================================================
    # STOP SPEAKING
    # ========================================================

    def stop_speaking(self):

        try:

            self.speaker.stop()

            self.is_speaking = False

            self.add_activity(
                "Speech stopped by user"
            )

            self.set_status(
                "ONLINE",
                self.online
            )

            self.send_button.config(
                state="normal"
            )

            self.talk_button.config(
                state="normal"
            )

        except Exception as error:

            self.add_activity(
                f"Stop error: {error}"
            )

    # ========================================================
    # VOICE INPUT
    # ========================================================

    def start_voice(self):

        if self.is_listening:
            return

        if self.is_speaking:

            self.stop_speaking()

        self.is_listening = True

        self.talk_button.config(
            state="disabled"
        )

        self.send_button.config(
            state="disabled"
        )

        self.set_status(
            "LISTENING",
            self.accent
        )

        self.add_activity(
            "Microphone activated"
        )

        threading.Thread(
            target=self.listen_for_command,
            daemon=True
        ).start()

    # ========================================================
    # LISTEN
    # ========================================================

    def listen_for_command(self):

        try:

            text = self.listener.listen()

            self.root.after(
                0,
                self.process_voice_result,
                text
            )

        except Exception as error:

            self.root.after(
                0,
                self.voice_error,
                error
            )

    # ========================================================
    # VOICE RESULT
    # ========================================================

    def process_voice_result(
        self,
        text
    ):

        self.is_listening = False

        if not text:

            self.add_activity(
                "No voice command detected"
            )

            self.set_status(
                "ONLINE",
                self.online
            )

            self.talk_button.config(
                state="normal"
            )

            self.send_button.config(
                state="normal"
            )

            return

        self.add_activity(
            f"Voice recognized: {text}"
        )

        self.add_message(
            "YOU",
            text
        )

        self.set_status(
            "THINKING",
            self.warning
        )

        threading.Thread(
            target=self.process_message,
            args=(text,),
            daemon=True
        ).start()

    # ========================================================
    # VOICE ERROR
    # ========================================================

    def voice_error(
        self,
        error
    ):

        self.is_listening = False

        self.add_activity(
            f"Voice error: {error}"
        )

        self.set_status(
            "ERROR",
            self.error
        )

        self.talk_button.config(
            state="normal"
        )

        self.send_button.config(
            state="normal"
        )

    # ========================================================
    # GENERAL ERROR
    # ========================================================

    def show_error(
        self,
        error
    ):

        self.add_message(
            "LEO ERROR",
            str(error)
        )

        self.add_activity(
            f"Error: {error}"
        )

        self.set_status(
            "ERROR",
            self.error
        )

        self.send_button.config(
            state="normal"
        )

        self.talk_button.config(
            state="normal"
        )

    # ========================================================
    # RUN
    # ========================================================

    def run(self):

        self.input_box.focus_set()

        self.root.mainloop()


# ============================================================
# START LEO HUD
# ============================================================

if __name__ == "__main__":

    leo_hud = LeoHome()

    leo_hud.run()