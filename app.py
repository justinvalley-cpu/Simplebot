import streamlit as st

st.title("🤖 SimpleBot")

st.markdown("""
<style>

/* SimpleBot title */
.simplebot-title {
    position: fixed;
    top: 20%;
    left: 50%;
    transform: translateX(-50%);
    text-align: center;
    width: 100%;
    z-index: 10;
}

/* Chat messages */
.chat-container {
    position: fixed;
    top: 30%;
    left: 50%;
    transform: translateX(-50%);
    width: 90%;
    max-width: 700px;
    height: 45%;
    overflow-y: auto;
}

/* Message input */
.stChatInput {
    position: fixed;
    bottom: 10%;
    left: 50%;
    width: 90%;
}

</style>
""", unsafe_allow_html=True)

st.html("""
<style>
h1 {
    position: fixed;
    top: 40%;
    left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
    width: 100%;
}
</style>
""")

CHAT_HTML = """
<div style="
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 90%;
    max-width: 500px;
    display: flex;
    gap: 8px;
    align-items: center;
">
    <input id="chatbox" type="text"
        placeholder="Message SimpleBot"
        style="
        flex: 1;
        min-width: 0;
        padding: 14px;
        border-radius: 10px;
        border: 1px solid #888;
        font-size: 16px;
    ">

    <button id="send"
        style="
        padding: 14px 18px;
        border-radius: 10px;
        cursor: pointer;
    ">
        ↑
    </button>
</div>
"""

CHAT_JS = """
export default function(component) {
    const { parentElement, setStateValue } = component;

    const input = parentElement.querySelector("#chatbox");
    const button = parentElement.querySelector("#send");

    function sendMessage() {
        const text = input.value.trim();

        if (!text) return;

        input.blur();
        input.value = "";

        setStateValue("submission", {
            text: text,
            id: Date.now()
        });
    }

    button.onclick = sendMessage;

    input.addEventListener("keydown", function(event) {
        if (event.key === "Enter") {
            event.preventDefault();
            sendMessage();
        }
    });
}
"""

chatbox = st.components.v2.component(
    "simplebot_input",
    html=CHAT_HTML,
    js=CHAT_JS,
)

chatbox(
    key="simplebot_input",
    default={"submission": None},
    on_submission_change=lambda: None
)

submission = st.session_state.get(
    "simplebot_input", {}
).get("submission")

if submission and submission["id"] != st.session_state.get("last_id"):

    st.session_state.last_id = submission["id"]
    message = submission["text"]

else:
    message = None
if message:
    st.chat_message("user").write(message)

    if "hello" in message.lower():
        response = "Hey there! Ready to write some Python?"
    elif "joke" in message.lower():
        response = "Why do programmers prefer dark mode? Because light attracts bugs!"
    elif "what is the best food to eat?" in message.lower():
        response = "Pizza is the best food, no other food!"
    elif "how are you doing?" in message.lower():
        response = "I'm doing great! Is there anything you would like to ask me?"
    elif "can you answer my it questions?" in message.lower():
        response = "I will try my best. Though keep in mind I am still learning"
    elif "why won't my computer turn on?" in message.lower():
        response = "Hmm... That's fustrating when your computer won't turn on. Let me help you! When your computer does not turn on it's usally caused by a power issue, loose cables, a dead battery, or hardware problems. Here are some easy trouble shooting steps you can take to solve the problem. 1. Check the power connection (make sure your computer is plugged in) 2. Check the battery if your using a Laptop (connect your laptop to its charger, let it charge for about 15 minutes then try turning it on again.) If not you may need to do more research or let a IT expert take a look at it."
    elif "i hate you" in message.lower():
        response = "Woah... Hate is a very strong word... What needs to be improved?"
    elif "how do i install software?" in message.lower():
        response = "Open up one of the following you have on your decice: App Store, Play Store, Chrome Store, MS Store, or open up a web brower and download it from there. STEP 1: Find the software you want to download. STEP 2: Download the Software. STEP 3: Open your insallation file (only if your on computer) But on your phone you just need to search for the app on your home screen of just ap open after it downloads."
    elif "what laptop do you recommend?" in message.lower():
        response = "I personally recommend my personal lapTop the Dell Insprion 14 2-in-1 2024 witn Intel Core 5. It's a good everyday workinng Laptop with 8gigs of ram which is good for a little more tasks then just basic webrowsing and email. I think it's a great Laptop for the vaule. If you were getting one today or would recommend getting the last verison of that LapTop for the current year you researching this question."
    elif "what's the weather like?" in message.lower():
        response = "Look outside!"
    elif "how's the weather?" in message.lower():
        response = "GET UP AND LOOK OUTSIDE!"
    else:
        response = "I'm still learning!"

    st.chat_message("assistant").write(response)
