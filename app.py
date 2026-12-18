CHAT_JS = """
export default function(component) {
    const { parentElement, setStateValue } = component;

    const input = parentElement.querySelector("#chatbox");
    const button = parentElement.querySelector("#send");

    function sendMessage() {
        const text = input.value.trim();
        if (!text) return;

        input.value = "";
        input.blur();

        setStateValue("submission", {
            text: text,
            id: Date.now()
        });
    }

    button.addEventListener("click", sendMessage);

    input.addEventListener("keydown", function(event) {
        if (event.key === "Enter") {
            event.preventDefault();
            sendMessage();
        }
    });
}
"""
    st.chat_message(item["role"]).write(item["content"])

# Gap between the last message and the "SimpleBot" title
st.html('<div style="height: 60px;"></div>')
