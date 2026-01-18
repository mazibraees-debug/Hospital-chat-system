document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("chat-form");
    const input = document.getElementById("question");
    const chatBox = document.getElementById("chat-box");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const question = input.value.trim();
        if (!question) return;

        // Show user message
        const userMsg = document.createElement("div");
        userMsg.className = "message user";
        userMsg.textContent = question;
        chatBox.appendChild(userMsg);

        // Show bot placeholder
        const botMsg = document.createElement("div");
        botMsg.className = "message bot";
        botMsg.textContent = "Generating answer...";
        chatBox.appendChild(botMsg);
        chatBox.scrollTop = chatBox.scrollHeight;

        try {
            // Send JSON to Flask
            const response = await fetch("/ask", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ question: question })
            });

            const data = await response.json();
            botMsg.textContent = data.answer;
            chatBox.scrollTop = chatBox.scrollHeight;

        } catch (err) {
            botMsg.textContent = "Error generating answer.";
            console.error(err);
        }

        input.value = "";
    });
});
