document.addEventListener('DOMContentLoaded', () => {
    const chatboxContainer = document.getElementById('chatbox-container');
    const chatboxClose = document.getElementById('chatbox-close');
    const messageButton = document.getElementById('message-button');
    const chatboxBody = document.getElementById('chatbox-body');
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.getElementById('send-button');

    const openChatbox = () => {
        chatboxContainer.classList.add('open');
        messageButton.style.display = 'none';
    };

    const closeChatbox = () => {
        chatboxContainer.classList.remove('open');
        messageButton.style.display = 'flex';
    };

    setTimeout(openChatbox, 2000);

    chatboxClose.addEventListener('click', closeChatbox);

    messageButton.addEventListener('click', () => {
        if (chatboxContainer.classList.contains('open')) {
            closeChatbox();
        } else {
            openChatbox();
        }
    });

    let conversationState = {
        messages: [],
        user_message: "",
        llm_response: null,
        intent: null,
        name: null,
        email: null,
        platforms: [],
        lead_mode: false,
        lead_captured: null,
        retrieved_content: null
    };

    // 🔥 Modal function
    const showLeadModal = (lead) => {
        const modal = document.createElement('div');
        modal.classList.add('lead-modal');

        modal.innerHTML = `
            <div class="modal-content">
                <h3>Lead Captured</h3>
                <p><strong>Name:</strong> ${lead.name}</p>
                <p><strong>Email:</strong> ${lead.email}</p>
                <p><strong>Platform:</strong> ${lead.platform}</p>
                <button id="close-modal">Close</button>
            </div>
        `;

        document.body.appendChild(modal);

        document.getElementById('close-modal').onclick = () => {
            modal.remove();
        };
    };

    const showThinking = () => {
        const thinkingElement = document.createElement('p');
        thinkingElement.classList.add('agent-message');
        thinkingElement.id = 'thinking-message';
        thinkingElement.textContent = 'Thinking...';

        chatboxBody.appendChild(thinkingElement);
        chatboxBody.scrollTop = chatboxBody.scrollHeight;
    };

    const removeThinking = () => {
        const el = document.getElementById('thinking-message');
        if (el) el.remove();
    };

    const sendMessage = async () => {
        const userMessageText = chatInput.value.trim();
        if (userMessageText !== '') {

            // show user message
            const userMessageElement = document.createElement('p');
            userMessageElement.classList.add('customer-message');
            userMessageElement.textContent = userMessageText;
            chatboxBody.appendChild(userMessageElement);

            chatInput.value = '';
            chatboxBody.scrollTop = chatboxBody.scrollHeight;

            showThinking();

            try {
                const response = await fetch("https://aquib8112--autostream-backend-serve.modal.run/chat", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        message: userMessageText,
                        state: conversationState
                    })
                });

                const data = await response.json();

                removeThinking();

                // update state
                conversationState = data.state;

                // show agent response
                const agentResponseElement = document.createElement('p');
                agentResponseElement.classList.add('agent-message');
                agentResponseElement.textContent = data.response;
                chatboxBody.appendChild(agentResponseElement);

                chatboxBody.scrollTop = chatboxBody.scrollHeight;

                // 🔥 Lead capture check
                if (data.state.lead_captured) {
                    const lead = data.state.lead_captured;

                    // Option 1: alert (quick demo)
                    alert(
                        `Lead Captured!\n\nName: ${lead.name}\nEmail: ${lead.email}\nPlatform: ${lead.platform}`
                    );

                    // Option 2: modal (better UX)
                    showLeadModal(lead);
                }

            } catch (err) {
                removeThinking();
                const errorElement = document.createElement('p');
                errorElement.classList.add('agent-message');
                errorElement.textContent = "Error connecting to server.";
                chatboxBody.appendChild(errorElement);
            }
        }
    };

    sendButton.addEventListener('click', sendMessage);

    chatInput.addEventListener('keypress', (event) => {
        if (event.key === 'Enter') {
            sendMessage();
        }
    });
});