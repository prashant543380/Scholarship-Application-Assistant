
// ==========================================
// SCHOLARAI — PROFESSIONAL FRONTEND
// ==========================================

// DOM ELEMENTS

const messageInput = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");
const micButton = document.getElementById("micButton");

const chatArea = document.getElementById("chatArea");
const chatMessages = document.getElementById("chatMessages");

const welcomeSection = document.getElementById("welcomeSection");

const newChatButton = document.getElementById("newChat");
const languageSelect = document.getElementById("languageSelect");

// BACKEND API

const API_URL = "http://127.0.0.1:8000";

// STATE

let isSending = false;
let conversationStarted = false;


// ==========================================
// INITIALIZE ICONS
// ==========================================

function refreshIcons() {

    if (window.lucide) {
        lucide.createIcons();
    }

}


// ==========================================
// WELCOME SCREEN
// ==========================================

function hideWelcome() {

    if (welcomeSection) {
        welcomeSection.style.display = "none";
    }

    conversationStarted = true;

}

function showWelcome() {

    if (welcomeSection) {
        welcomeSection.style.display = "";
    }

    conversationStarted = false;

}


// ==========================================
// ADD MESSAGE TO CHAT
// ==========================================

function addMessage(text, sender) {

    const message = document.createElement("div");

    message.classList.add("message", sender);

    message.textContent = text;

    chatMessages.appendChild(message);

    scrollToBottom();

    return message;

}


// ==========================================
// SCROLL CHAT TO BOTTOM
// ==========================================

function scrollToBottom() {

    requestAnimationFrame(() => {

        chatArea.scrollTo({
            top: chatArea.scrollHeight,
            behavior: "smooth"
        });

    });

}


// ==========================================
// SEND MESSAGE TO BACKEND
// ==========================================

async function sendMessage() {

    const text = messageInput.value.trim();

    if (!text || isSending) {
        return;
    }

    // Hide welcome screen

    hideWelcome();

    // Display user message

    addMessage(text, "user");

    messageInput.value = "";

    messageInput.style.height = "auto";

    isSending = true;

    sendButton.disabled = true;

    // Loading indicator

    const loadingMessage = document.createElement("div");

    loadingMessage.classList.add("message", "assistant");

    loadingMessage.textContent = "ScholarAI is thinking...";

    chatMessages.appendChild(loadingMessage);

    scrollToBottom();


    try {

        const response = await fetch(`${API_URL}/api/chat`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                message: text,

                language: languageSelect.value

            })

        });


        if (!response.ok) {

            throw new Error(
                `Server returned ${response.status}`
            );

        }


        const result = await response.json();

        loadingMessage.remove();


        addMessage(
            result.response || "No response received.",
            "assistant"
        );


    } catch (error) {

        loadingMessage.remove();

        addMessage(
            "Unable to connect to ScholarAI. Please check whether your Python backend is running.",
            "assistant"
        );

        console.error("API Error:", error);


    } finally {

        isSending = false;

        sendButton.disabled = false;

        messageInput.focus();

    }

}


// ==========================================
// SEND BUTTON
// ==========================================

sendButton.addEventListener("click", sendMessage);


// ==========================================
// ENTER TO SEND
// SHIFT + ENTER FOR NEW LINE
// ==========================================

messageInput.addEventListener("keydown", function(event) {

    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        !event.isComposing
    ) {

        event.preventDefault();

        sendMessage();

    }

});


// ==========================================
// AUTO-RESIZE TEXTAREA
// ==========================================

messageInput.addEventListener("input", function() {

    this.style.height = "auto";

    this.style.height =
        Math.min(this.scrollHeight, 150) + "px";

});


// ==========================================
// VOICE INPUT
// ==========================================

const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

if (SpeechRecognition) {

    const recognition = new SpeechRecognition();

    recognition.continuous = false;

    recognition.interimResults = false;

    let isListening = false;


    micButton.addEventListener("click", function() {

        if (isListening) {
            recognition.stop();
            return;
        }

        recognition.lang =
            languageSelect.value === "Hindi"
                ? "hi-IN"
                : "en-IN";

        try {

            recognition.start();

            isListening = true;

            micButton.classList.add("listening");

            micButton.title = "Listening...";

        } catch (error) {

            console.error("Microphone Error:", error);

        }

    });


    recognition.onresult = function(event) {

        messageInput.value =
            event.results[0][0].transcript;

        messageInput.dispatchEvent(
            new Event("input")
        );

        messageInput.focus();

    };


    recognition.onerror = function(event) {

        console.error("Voice Recognition:", event.error);

        if (event.error !== "no-speech") {
            alert("Voice recognition failed. Please try again.");
        }

    };


    recognition.onend = function() {

        isListening = false;

        micButton.classList.remove("listening");

        micButton.title = "Voice input";

    };


} else {

    micButton.addEventListener("click", function() {

        alert(
            "Your browser does not support voice recognition."
        );

    });

}


// ==========================================
// SUGGESTION BUTTONS
// ==========================================

const suggestionPrompts = {

    "Find my pathway":
        "Help me understand my scholarship application pathway.",

    "Document checklist":
        "Help me understand the documents required for my scholarship.",

    "Check my profile":
        "Please review my student profile and missing information."

};


document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", function() {

        const title =
            button.querySelector("strong").textContent.trim();

        const prompt = suggestionPrompts[title];

        if (prompt) {

            messageInput.value = prompt;

            messageInput.focus();

            messageInput.dispatchEvent(
                new Event("input")
            );

        }

    });

});


// ==========================================
// NEW CONVERSATION
// ==========================================

newChatButton.addEventListener("click", async function() {

    if (isSending) {
        return;
    }

    const confirmed = confirm(
        "Start a new conversation? Your current chat will be cleared."
    );

    if (!confirmed) {
        return;
    }

    newChatButton.disabled = true;

    try {

        const response = await fetch(
            `${API_URL}/api/reset`,
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error("Unable to reset backend conversation.");
        }

        // Clear frontend messages

        chatMessages.innerHTML = "";

        messageInput.value = "";

        messageInput.style.height = "auto";

        // Restore welcome screen

        showWelcome();

        chatArea.scrollTop = 0;

    } catch (error) {

        console.error("Reset Error:", error);

        alert(
            "Could not reset the conversation. Please check your backend."
        );

    } finally {

        newChatButton.disabled = false;

        messageInput.focus();

    }

});


// ==========================================
// INITIALIZE APPLICATION
// ==========================================

document.addEventListener("DOMContentLoaded", function() {

    showWelcome();

    refreshIcons();

    console.log("ScholarAI frontend initialized successfully.");

});
