
const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const messages = document.getElementById("messages");
const welcome = document.getElementById("welcome");
const sendButton = form.querySelector("button");

let history = [];

function addMessage(type, text) {
    welcome.style.display = "none";

    const div = document.createElement("div");
    div.className = "message " + type;
    div.textContent = text;

    messages.appendChild(div);

    window.scrollTo({
        top: document.body.scrollHeight,
        behavior: "smooth"
    });

    return div;
}

form.addEventListener("submit", async function(e) {
    e.preventDefault();

    const message = input.value.trim();

    if (!message || sendButton.disabled) return;

    addMessage("user", message);

    input.value = "";
    sendButton.disabled = true;

    const loading = addMessage("ai", "Thinking...");

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                history: history
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Server error");
        }

        loading.textContent = data.reply;

        history.push(
            { role: "user", text: message },
            { role: "model", text: data.reply }
        );

        history = history.slice(-24);

    } catch (error) {
        loading.textContent = "Error: " + error.message;
    }

    sendButton.disabled = false;
    input.focus();
});
