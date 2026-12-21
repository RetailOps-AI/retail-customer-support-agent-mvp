import {
    getAccessToken,
    getCurrentUser,
    logout,
    showMessage
} from "./auth.js";


const chatToggle =
    document.getElementById("chatToggle");

const chatWindow =
    document.getElementById("chatWindow");

const closeChat =
    document.getElementById("closeChat");

const chatMessages =
    document.getElementById("chatMessages");

const chatForm =
    document.getElementById("chatForm");

const chatInput =
    document.getElementById("chatInput");

const chatSuggestions =
    document.getElementById("chatSuggestions");

const sendMessageButton =
    document.getElementById("sendMessage");


// Track the current chat request

let pendingRequest = null;


// Open chatbot

function openChatWindow() {
        console.log("openChatWindow invoked");


    if (!getAccessToken()) {
                console.log("Access token is unavailable");

        return;
    }

    chatWindow.hidden = false;

    chatToggle.setAttribute("aria-expanded", "true");

    chatInput.focus();
}


// Close chatbot

function closeChatWindow() {

    chatWindow.hidden = true;

    chatToggle.setAttribute("aria-expanded", "false");
}


// Add message

function addMessage(message, role) {

    const messageElement =
        document.createElement("div");

    messageElement.classList.add("chat-message");

    if (role === "user") {

        messageElement.classList.add("user-message");

    } else {

        messageElement.classList.add("assistant-message");

    }

    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageElement;
}


// Initialize chatbot after successful login

function initializeChatbot() {

    resetChatbot();

    const customer = getCurrentUser();

    const username = customer?.username || "there";

    addMessage(
        `Hi ${username}! How can I help you today? ` +
        `You can ask me about your orders and shipments.`,
        "assistant"
    );
}


// Enable or disable message input

function setLoading(isLoading) {

    chatInput.disabled = isLoading;

    sendMessageButton.disabled = isLoading;

    sendMessageButton.textContent =
        isLoading ? "Wait..." : "Send";
}


// Clear chatbot after logout

function resetChatbot() {

    if (pendingRequest) {

        pendingRequest.abort();

        pendingRequest = null;
    }

    closeChatWindow();

    chatMessages.replaceChildren();

    chatInput.value = "";

    chatSuggestions.hidden = false;

    setLoading(false);
}


// Send message to AI backend

async function handleMessage(message) {
    const token = getAccessToken();
    if (!token || pendingRequest) {
        return;
    }
    const text = message.trim();
    if (!text || text.length > 1000) {
        return;
    }

    // Display customer message
    addMessage(text, "user");
    chatInput.value = "";
    chatSuggestions.hidden = true;
    setLoading(true);

    // Display temporary assistant message
    const loadingMessage = addMessage(
        "Thinking...",
        "assistant"
    );

    loadingMessage.classList.add("chat-loading");
    const controller = new AbortController();
    pendingRequest = controller;

    try {
        const response = await fetch("/api/v1/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify({
                message: text
            }),
            signal: controller.signal
        });

        // Ignore responses from an old login or request
        if (token !== getAccessToken() || pendingRequest !== controller) {
            return;
        }
        // Handle expired or invalid authentication
        if (response.status === 401) {
            logout();
            showMessage(
                "Your session has expired. Please sign in again.",
                "warning"
            );
            return;
        }
        // Read AI response
        const data = await response.json();
        if (token !== getAccessToken() || pendingRequest !== controller) {
            return;
        }
        if (!response.ok) {
            throw new Error(
                typeof data.detail === "string"
                    ? data.detail
                    : "Unable to process your enquiry."
            );
        }

        if (typeof data.message !== "string" || !data.message.trim()) {
            throw new Error("No valid response received from AI assistant.");
        }

        // Remove loading message
        loadingMessage.remove();

        // Display AI-generated response
        addMessage(data.message, "assistant");
    } catch (error) {
        if (error.name === "AbortError" || pendingRequest !== controller || token !== getAccessToken()) {
            return;
        }
        loadingMessage.remove();
        addMessage(
            "Sorry, I am unable to process your request " +
            "at the moment. Please try again.",
            "assistant"
        );
    } finally {
        if (pendingRequest === controller) {
            loadingMessage.remove();
            pendingRequest = null;
            setLoading(false);
            chatInput.focus();
        }
    }
}


// Toggle chatbot

chatToggle.addEventListener("click", () => {
    if (chatWindow.hidden) {
        openChatWindow();
    } else {
        closeChatWindow();
    }
});


// Close chatbot

closeChat.addEventListener("click", () => {

    closeChatWindow();

    chatToggle.focus();

});


// Submit customer message

chatForm.addEventListener("submit", async event => {

    event.preventDefault();

    await handleMessage(chatInput.value);

});


// Handle suggested questions

document.querySelectorAll(".suggestion-btn")
    .forEach(button => {

        button.addEventListener("click", () => {

            chatInput.value = button.textContent.trim();

            chatInput.focus();

        });

    });


// Listen for login

document.addEventListener(
    "auth:login",
    initializeChatbot
);


// Listen for logout

document.addEventListener(
    "auth:logout",
    resetChatbot
);