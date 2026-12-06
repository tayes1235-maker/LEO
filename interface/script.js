/* =========================================================
   LEO AI — FRONTEND
   ========================================================= */

const BACKEND_URL = "http://127.0.0.1:8765";


/* =========================================================
   ELEMENTS
   ========================================================= */

const messageInput =
    document.getElementById("commandInput");

const sendButton =
    document.getElementById("sendButton");

const messages =
    document.getElementById("conversationLog");

const talkButton =
    document.getElementById("talkButton");

const stopButton =
    document.getElementById("stopButton");

const leoStatus =
    document.getElementById("leoStatus");

const leoSubStatus =
    document.getElementById("leoSubStatus");

const systemStatus =
    document.getElementById("systemStatus");

const activityLog =
    document.getElementById("activityLog");

const navItems =
    document.querySelectorAll(".nav-item");

const closeChat =
    document.querySelector(".chat-close");

const topButtons =
    document.querySelectorAll(".top-button");

const iconButtons =
    document.querySelectorAll(".icon-button");

const sideIcons =
    document.querySelectorAll(".side-icon");


/* =========================================================
   STATE
   ========================================================= */

let listening = false;
let processing = false;


/* =========================================================
   ACTIVITY LOG
   ========================================================= */

function addActivity(text) {

    if (!activityLog) {
        return;
    }

    const entry =
        document.createElement("div");

    entry.classList.add(
        "activity-entry"
    );

    const time =
        document.createElement("span");

    time.classList.add(
        "activity-time"
    );

    const now =
        new Date();

    time.textContent =
        now.toLocaleTimeString(
            [],
            {
                hour: "2-digit",
                minute: "2-digit"
            }
        );

    const message =
        document.createElement("span");

    message.textContent = text;

    entry.appendChild(time);
    entry.appendChild(message);

    activityLog.appendChild(entry);

    activityLog.scrollTop =
        activityLog.scrollHeight;
}


/* =========================================================
   ADD CHAT MESSAGE
   ========================================================= */

function addMessage(text, type) {

    if (!messages) {
        return;
    }

    const message =
        document.createElement("div");

    message.classList.add(
        "message"
    );

    if (type === "user") {

        message.classList.add(
            "user"
        );

    } else {

        message.classList.add(
            "leo"
        );
    }

    message.textContent = text;

    messages.appendChild(message);

    messages.scrollTop =
        messages.scrollHeight;
}


/* =========================================================
   UPDATE LEO STATUS
   ========================================================= */

function setLeoStatus(
    status,
    subStatus
) {

    if (leoStatus) {

        leoStatus.textContent =
            status;
    }

    if (leoSubStatus) {

        leoSubStatus.textContent =
            subStatus;
    }
}


/* =========================================================
   BACKEND CONNECTION TEST
   ========================================================= */

async function checkBackend() {

    try {

        const response =
            await fetch(
                `${BACKEND_URL}/listen`,
                {
                    method: "GET"
                }
            );

        if (!response.ok) {

            throw new Error(
                `Backend returned ${response.status}`
            );
        }

        if (systemStatus) {

            systemStatus.textContent =
                "ONLINE";
        }

        addActivity(
            "Python backend connected."
        );

        return true;

    } catch (error) {

        console.error(
            "LEO backend connection error:",
            error
        );

        if (systemStatus) {

            systemStatus.textContent =
                "OFFLINE";
        }

        addActivity(
            "Unable to connect to Python backend."
        );

        return false;
    }
}


/* =========================================================
   SEND COMMAND TO PYTHON
   ========================================================= */

async function sendMessage() {

    if (!messageInput) {
        return;
    }

    if (processing) {
        return;
    }

    const text =
        messageInput.value.trim();

    if (!text) {
        return;
    }


    /* =====================================================
       USER MESSAGE
       ===================================================== */

    addMessage(
        text,
        "user"
    );

    addActivity(
        `Command sent: ${text}`
    );

    messageInput.value = "";


    /* =====================================================
       STATUS
       ===================================================== */

    processing = true;

    setLeoStatus(
        "THINKING",
        "LEO is processing your command..."
    );


    /* =====================================================
       SEND TO PYTHON BACKEND
       ===================================================== */

    try {

        const response =
            await fetch(
                `${BACKEND_URL}/command`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        command: text
                    })
                }
            );


        if (!response.ok) {

            throw new Error(
                `Backend returned ${response.status}`
            );
        }


        const data =
            await response.json();


        /* =================================================
           GET BACKEND RESPONSE
           ================================================= */

        const reply =
            data.response ||
            data.reply ||
            data.message ||
            data.result;


        if (reply) {

            addMessage(
                reply,
                "leo"
            );

            addActivity(
                "LEO responded."
            );

        } else {

            addMessage(
                "LEO completed the command.",
                "leo"
            );

            addActivity(
                "Command completed."
            );
        }


        setLeoStatus(
            "STANDBY",
            "Waiting for command..."
        );


    } catch (error) {

        console.error(
            "LEO backend error:",
            error
        );


        addMessage(
            "I can't connect to the LEO Python backend.",
            "leo"
        );


        addActivity(
            "Backend connection failed."
        );


        setLeoStatus(
            "ERROR",
            "Python backend connection failed."
        );

    } finally {

        processing = false;
    }
}


/* =========================================================
   ENTER TO SEND
   ========================================================= */

if (messageInput) {

    messageInput.addEventListener(
        "keydown",
        function(event) {

            if (
                event.key === "Enter"
            ) {

                event.preventDefault();

                sendMessage();
            }
        }
    );
}


/* =========================================================
   SEND BUTTON
   ========================================================= */

if (sendButton) {

    sendButton.addEventListener(
        "click",
        function() {

            sendMessage();
        }
    );
}


/* =========================================================
   TALK BUTTON
   ========================================================= */

if (talkButton) {

    talkButton.addEventListener(
        "click",
        async function() {

            if (listening) {
                return;
            }

            if (processing) {
                return;
            }


            listening = true;


            setLeoStatus(
                "LISTENING",
                "Listening for your command..."
            );


            addActivity(
                "Microphone activated."
            );


            talkButton.classList.add(
                "listening"
            );


            try {

                const response =
                    await fetch(
                        `${BACKEND_URL}/listen`,
                        {
                            method: "GET"
                        }
                    );


                if (!response.ok) {

                    throw new Error(
                        "Microphone request failed."
                    );
                }


                const data =
                    await response.json();


                const command =
                    data.command ||
                    data.text ||
                    data.message;


                if (command) {

                    if (messageInput) {

                        messageInput.value =
                            command;
                    }


                    addActivity(
                        "Voice command received."
                    );


                    await sendMessage();

                } else {

                    setLeoStatus(
                        "STANDBY",
                        "No command detected."
                    );


                    addActivity(
                        "No voice command detected."
                    );
                }


            } catch (error) {

                console.error(
                    "Voice error:",
                    error
                );


                addMessage(
                    "I can't connect to the LEO microphone.",
                    "leo"
                );


                addActivity(
                    "Microphone connection failed."
                );


                setLeoStatus(
                    "ERROR",
                    "Microphone connection failed."
                );

            } finally {

                listening = false;


                talkButton.classList.remove(
                    "listening"
                );
            }
        }
    );
}


/* =========================================================
   STOP BUTTON
   ========================================================= */

if (stopButton) {

    stopButton.addEventListener(
        "click",
        function() {

            listening = false;
            processing = false;


            setLeoStatus(
                "STOPPED",
                "LEO stopped."
            );


            addActivity(
                "LEO stopped by user."
            );


            if (talkButton) {

                talkButton.classList.remove(
                    "listening"
                );
            }


            /* =============================================
               STOP BROWSER SPEECH
               ============================================= */

            if (
                window.speechSynthesis &&
                window.speechSynthesis.speaking
            ) {

                window.speechSynthesis.cancel();
            }


            /* =============================================
               STOP SPEECH RECOGNITION
               ============================================= */

            if (
                window.recognition &&
                typeof window.recognition.stop ===
                    "function"
            ) {

                try {

                    window.recognition.stop();

                } catch (error) {

                    console.log(
                        "Speech recognition already stopped."
                    );
                }
            }


            setTimeout(
                function() {

                    setLeoStatus(
                        "STANDBY",
                        "Waiting for command..."
                    );

                },
                1200
            );
        }
    );
}


/* =========================================================
   SIDEBAR NAVIGATION
   ========================================================= */

navItems.forEach(
    function(item) {

        item.addEventListener(
            "click",
            function() {

                navItems.forEach(
                    function(nav) {

                        nav.classList.remove(
                            "active"
                        );
                    }
                );


                this.classList.add(
                    "active"
                );


                const page =
                    this.dataset.page ||
                    this.textContent.trim();


                console.log(
                    "LEO page:",
                    page
                );


                addActivity(
                    `${page} section opened.`
                );


                /* =========================================
                   SPECIAL SECTIONS
                   ========================================= */

                if (
                    page.toLowerCase() ===
                    "chat"
                ) {

                    setLeoStatus(
                        "STANDBY",
                        "Ready for your command."
                    );

                } else if (
                    page.toLowerCase() ===
                    "tasks"
                ) {

                    setLeoStatus(
                        "TASKS",
                        "Task system selected."
                    );

                } else if (
                    page.toLowerCase() ===
                    "memory"
                ) {

                    setLeoStatus(
                        "MEMORY",
                        "LEO memory selected."
                    );

                } else if (
                    page.toLowerCase()
                        .includes("knowledge")
                ) {

                    setLeoStatus(
                        "KNOWLEDGE",
                        "Knowledge Base selected."
                    );
                }
            }
        );
    }
);


/* =========================================================
   CLOSE CHAT PANEL
   ========================================================= */

if (closeChat) {

    closeChat.addEventListener(
        "click",
        function() {

            const panel =
                document.querySelector(
                    ".chat-panel"
                );


            if (!panel) {
                return;
            }


            if (
                panel.style.display ===
                "none"
            ) {

                panel.style.display =
                    "flex";

                addActivity(
                    "Chat Log opened."
                );

            } else {

                panel.style.display =
                    "none";

                addActivity(
                    "Chat Log closed."
                );
            }
        }
    );
}


/* =========================================================
   TOP HOME BUTTONS
   ========================================================= */

topButtons.forEach(
    function(button) {

        button.addEventListener(
            "click",
            function() {

                const text =
                    this.textContent
                        .trim()
                        .toLowerCase();


                /* =========================================
                   HOME
                   ========================================= */

                if (
                    text.includes("home")
                ) {

                    topButtons.forEach(
                        function(item) {

                            item.classList.remove(
                                "active"
                            );
                        }
                    );


                    this.classList.add(
                        "active"
                    );


                    setLeoStatus(
                        "STANDBY",
                        "Home — waiting for command..."
                    );


                    addActivity(
                        "Home opened."
                    );


                    return;
                }


                /* =========================================
                   HELP
                   ========================================= */

                if (
                    text.includes("help")
                ) {

                    addActivity(
                        "Help selected."
                    );


                    setLeoStatus(
                        "HELP",
                        "Ask LEO what you need."
                    );


                    return;
                }
            }
        );
    }
);


/* =========================================================
   TOP ICON BUTTONS
   ========================================================= */

iconButtons.forEach(
    function(button) {

        button.addEventListener(
            "click",
            function() {

                const title =
                    this.getAttribute(
                        "title"
                    );


                if (
                    title ===
                    "Settings"
                ) {

                    addActivity(
                        "Settings selected."
                    );


                    setLeoStatus(
                        "SETTINGS",
                        "Settings selected."
                    );


                    return;
                }


                if (
                    title ===
                    "Notifications"
                ) {

                    addActivity(
                        "Notifications selected."
                    );


                    setLeoStatus(
                        "NOTIFICATIONS",
                        "Notifications selected."
                    );


                    return;
                }
            }
        );
    }
);


/* =========================================================
   SIDEBAR BOTTOM ICONS
   ========================================================= */

sideIcons.forEach(
    function(button) {

        button.addEventListener(
            "click",
            function() {

                const title =
                    this.getAttribute(
                        "title"
                    );


                /* =========================================
                   HOME
                   ========================================= */

                if (
                    title ===
                    "Home"
                ) {

                    setLeoStatus(
                        "STANDBY",
                        "Home — waiting for command..."
                    );


                    addActivity(
                        "Home opened."
                    );


                    return;
                }


                /* =========================================
                   SETTINGS
                   ========================================= */

                if (
                    title ===
                    "Settings"
                ) {

                    setLeoStatus(
                        "SETTINGS",
                        "Settings selected."
                    );


                    addActivity(
                        "Settings selected."
                    );


                    return;
                }


                /* =========================================
                   NOTIFICATIONS
                   ========================================= */

                if (
                    title ===
                    "Notifications"
                ) {

                    setLeoStatus(
                        "NOTIFICATIONS",
                        "Notifications selected."
                    );


                    addActivity(
                        "Notifications selected."
                    );


                    return;
                }
            }
        );
    }
);


/* =========================================================
   STARTUP
   ========================================================= */

console.log(
    "🦁 LEO interface loaded."
);


addActivity(
    "LEO interface initialized."
);


setLeoStatus(
    "STANDBY",
    "Waiting for command..."
);


/* =========================================================
   FOCUS COMMAND BOX
   ========================================================= */

if (messageInput) {

    messageInput.focus();
}


/* =========================================================
   CHECK PYTHON BACKEND
   ========================================================= */

checkBackend();