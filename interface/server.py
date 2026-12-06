from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import sys


# ============================================================
# ALLOW PYTHON TO FIND THE LEO PROJECT
# ============================================================

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)


# ============================================================
# LEO COMPONENTS
# ============================================================

from core.brain import LeoBrain
from voice.listener import LeoListener


brain = LeoBrain()
listener = LeoListener()


# ============================================================
# SERVER
# ============================================================

class LeoServer(BaseHTTPRequestHandler):

    # ========================================================
    # SEND JSON RESPONSE
    # ========================================================

    def send_json(self, data, status=200):

        response = json.dumps(
            data,
            ensure_ascii=False
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Access-Control-Allow-Origin",
            "*"
        )

        self.send_header(
            "Access-Control-Allow-Methods",
            "GET, POST, OPTIONS"
        )

        self.send_header(
            "Access-Control-Allow-Headers",
            "Content-Type"
        )

        self.send_header(
            "Cache-Control",
            "no-cache"
        )

        self.end_headers()

        self.wfile.write(
            response
        )


    # ========================================================
    # OPTIONS
    # ========================================================

    def do_OPTIONS(self):

        self.send_json(
            {
                "status": "ok"
            }
        )


    # ========================================================
    # GET REQUESTS
    # ========================================================

    def do_GET(self):

        # ====================================================
        # BACKEND STATUS
        # ====================================================

        if self.path == "/status":

            self.send_json(
                {
                    "status": "online",
                    "leo": "active",
                    "message": "LEO backend is connected."
                }
            )

            return


        # ====================================================
        # VOICE LISTENING
        # ====================================================

        if self.path == "/listen":

            try:

                print()
                print("================================")
                print("HUD VOICE: Listening...")
                print("================================")

                # Listen through microphone
                command = listener.listen()

                # Nothing heard
                if not command:

                    self.send_json(
                        {
                            "error": "I couldn't hear you."
                        },
                        400
                    )

                    return

                print(
                    f"HUD VOICE COMMAND: {command}"
                )

                # ------------------------------------------
                # WAKE WORD CHECK
                # ------------------------------------------

                command_lower = (
                    command.lower().strip()
                )

                if command_lower in [
                    "leo",
                    "hey leo",
                    "okay leo",
                    "ok leo"
                ]:

                    response = (
                        "Yes, how can I help?"
                    )

                else:

                    # Send command to brain
                    response = brain.think(
                        command
                    )

                print(
                    f"LEO RESPONSE: {response}"
                )

                # Send result to browser
                self.send_json(
                    {
                        "command": command,
                        "response": response
                    }
                )

            except Exception as error:

                print(
                    f"VOICE SERVER ERROR: {error}"
                )

                self.send_json(
                    {
                        "error": str(error)
                    },
                    500
                )

            return


        # ====================================================
        # UNKNOWN GET ENDPOINT
        # ====================================================

        self.send_json(
            {
                "error": "Unknown endpoint"
            },
            404
        )


    # ========================================================
    # TEXT COMMANDS FROM HUD
    # ========================================================

    def do_POST(self):

        if self.path != "/command":

            self.send_json(
                {
                    "error": "Unknown endpoint"
                },
                404
            )

            return

        try:

            # ------------------------------------------------
            # READ REQUEST
            # ------------------------------------------------

            length = int(
                self.headers.get(
                    "Content-Length",
                    0
                )
            )

            body = self.rfile.read(
                length
            )


            # ------------------------------------------------
            # CONVERT JSON
            # ------------------------------------------------

            data = json.loads(
                body.decode("utf-8")
            )


            command = data.get(
                "command",
                ""
            ).strip()


            # ------------------------------------------------
            # CHECK EMPTY COMMAND
            # ------------------------------------------------

            if not command:

                self.send_json(
                    {
                        "error": "Empty command"
                    },
                    400
                )

                return


            print()
            print("================================")
            print(
                f"HUD COMMAND: {command}"
            )


            # ------------------------------------------------
            # WAKE WORD CHECK
            # ------------------------------------------------

            command_lower = (
                command.lower().strip()
            )


            if command_lower in [
                "leo",
                "hey leo",
                "okay leo",
                "ok leo"
            ]:

                response = (
                    "Yes, how can I help?"
                )

            else:

                # Send command to brain
                response = brain.think(
                    command
                )


            print(
                f"LEO RESPONSE: {response}"
            )

            print("================================")
            print()


            # ------------------------------------------------
            # SEND RESPONSE TO BROWSER
            # ------------------------------------------------

            self.send_json(
                {
                    "response": response
                }
            )


        except Exception as error:

            print(
                f"SERVER ERROR: {error}"
            )

            self.send_json(
                {
                    "error": str(error)
                },
                500
            )


# ============================================================
# START SERVER
# ============================================================

def main():

    server = HTTPServer(
        (
            "127.0.0.1",
            8765
        ),
        LeoServer
    )


    print("==============================")
    print("       LEO HUD SERVER")
    print("==============================")
    print("Server running on port 8765")
    print("Waiting for commands...")
    print()


    try:

        server.serve_forever()

    except KeyboardInterrupt:

        print()
        print(
            "LEO HUD SERVER STOPPED."
        )

        server.server_close()


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()