import re
import streamlit as st

st.title("🤖 SimpleBot")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_msg_id" not in st.session_state:
    st.session_state.last_msg_id = None

# 1. TOP SECTION: Title styling (centered above the bottom input bar) + bottom spacing
st.html("""
<style>
h1 {
    position: fixed;
    top: 72%;
    left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
    width: 100%;
    margin: 0;
    z-index: 20;
}

/* Solid dark cover so scrolling messages never show behind SimpleBot or the text box */
.bottom-cover {
    position: fixed;
    top: 66%;
    left: 0;
    width: 100%;
    height: 34%;
    background: var(--background-color, #0e1117);
    z-index: 15;
    pointer-events: none;
}

.stMainBlockContainer {
    padding-bottom: 42vh;
}
</style>

<div class="bottom-cover"></div>

<script>
(function() {
    const main = document.querySelector(".stMain") || document.documentElement;
    const container = document.querySelector(".stMainBlockContainer");
    if (!main || !container) return;

    let lastMsgCount = 0;

    const scrollToBottom = () => {
        main.scrollTop = main.scrollHeight;
    };

    const checkNewMessages = () => {
        const currentCount = container.querySelectorAll('[data-testid="stChatMessage"]').length;
        if (currentCount > lastMsgCount) {
            lastMsgCount = currentCount;
            requestAnimationFrame(() => {
                scrollToBottom();
                setTimeout(scrollToBottom, 120);
            });
        }
    };

    const observer = new MutationObserver(checkNewMessages);
    observer.observe(container, { childList: true, subtree: true });
})();
</script>
""")

# 2. MIDDLE SECTION: Input box + right-side send button HTML & JS
CHAT_HTML = """
<div style="
    position: fixed;
    top: 85%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 90%;
    max-width: 500px;
    display: flex;
    gap: 6px;
    align-items: center;
    z-index: 25;
">
    <input
        id="chatbox"
        type="text"
        placeholder="Message SimpleBot"
        style="
            flex: 1;
            min-width: 0;
            text-align: left;
            padding: 14px 18px;
            border-radius: 10px;
        "
    >

    <button
        id="send"
        type="button"
        style="
            padding: 14px 18px;
            border-radius: 10px;
            cursor: pointer;
            flex-shrink: 0;
        "
    >
        ↑
    </button>
</div>
"""

CHAT_JS = """
export default function(component) {
    const { parentElement, setTriggerValue } = component;

    const input = parentElement.querySelector("#chatbox");
    const button = parentElement.querySelector("#send");
    let seq = 0;

    function focusInput() {
        requestAnimationFrame(() => {
            input.focus({ preventScroll: true });
            setTimeout(() => input.focus({ preventScroll: true }), 80);
        });
    }

    function sendMessage() {
        const text = input.value.trim();
        if (!text) return;

        input.value = "";
        seq += 1;

        setTriggerValue("submission", {
            text: text,
            id: `${Date.now()}-${seq}`
        });

        focusInput();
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

def normalize_msg(user_text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", user_text.lower())
    return " ".join(cleaned.split())

def get_bot_reply(user_text: str) -> str:
    msg = normalize_msg(user_text)

    if "hello" in msg:
        return "Hey there! Ready to write some Python?"
    elif "joke" in msg:
        return "Why do programmers prefer dark mode? Because light attracts bugs!"
    elif "best food to eat" in msg:
        return "Pizza is the best food, no other food!"
    elif "how are you doing" in msg:
        return "I'm doing great! Is there anything you would like to ask me?"
    elif "can you answer my it questions" in msg:
        return "I will try my best. Though keep in mind I am still learning"
    elif "why won t my computer turn on" in msg or ("computer" in msg and "turn on" in msg):
        return (
            "First, make sure your computer is plugged in and getting power. "
            "If you're using a laptop, plug in the charger and let it charge for a little while. "
            "If you're using a desktop, check that all the cables are connected properly. "
            "If it still won't turn on, you might need someone from IT to take a look."
        )
    elif "slow" in msg and ("computer" in msg or "pc" in msg or "laptop" in msg):
        return (
            "1. Restart your computer. "
            "2. Close programs you're not using. "
            "3. Open Task Manager (Ctrl + Shift + Esc). "
            "4. Check if any program is using too much CPU or memory. "
            "5. Make sure you have enough free storage. "
            "6. Check for Windows updates. "
            "7. Run a security scan using Windows Security."
        )
    elif ("connect" in msg or "join" in msg) and ("wi fi" in msg or "wifi" in msg or "network" in msg):
        return (
            "Click the Wi-Fi icon on your computer and look for the network you want to connect to. "
            "Select it, enter the password if it asks for one, and click Connect. "
            "Once you're connected, you should be good to go."
        )
    elif "slow" in msg and ("internet" in msg or "wi fi" in msg or "wifi" in msg):
        return (
            "A few things could be causing this. You might be too far from your router, "
            "or there could be too many devices using the internet at once. "
            "Try moving closer to your router or disconnecting devices you're not using. "
            "Restarting your router might also help."
        )
    elif ("disconnect" in msg or "disconnecting" in msg or "dropping" in msg or "keeps dropping" in msg) and (
        "wi fi" in msg or "wifi" in msg or "internet" in msg
    ):
        return (
            "This usually happens when your Wi-Fi signal is weak or there's an issue with the connection. "
            "Try moving closer to your router and restarting your computer. "
            "If it keeps happening, your router or network settings might need to be checked."
        )
    elif "wi fi" in msg or "wifi" in msg or ("internet" in msg and ("not working" in msg or "down" in msg)):
        return (
            "Make sure Wi-Fi is enabled on your device and Airplane Mode is turned off. "
            "Try disconnecting and reconnecting to your network. If necessary, restart your router."
        )
    elif "i hate you" in msg:
        return "Woah... Hate is a very strong word... What needs to be improved?"
    elif "how do i install software" in msg or "install software" in msg:
        return (
            "Open up one of the following you have on your decice: App Store, Play Store, Chrome Store, "
            "MS Store, or open up a web brower and download it from there. STEP 1: Find the software you "
            "want to download. STEP 2: Download the Software. STEP 3: Open your insallation file (only if "
            "your on computer) But on your phone you just need to search for the app on your home screen "
            "of just ap open after it downloads."
        )
    elif "what laptop do you recommend" in msg or ("recommend" in msg and "laptop" in msg):
        return (
            "I personally recommend my personal lapTop the Dell Insprion 14 2-in-1 2024 witn Intel Core 5. "
            "It's a good everyday workinng Laptop with 8gigs of ram which is good for a little more tasks "
            "then just basic webrowsing and email. I think it's a great Laptop for the vaule. If you were "
            "getting one today or would recommend getting the last verison of that LapTop for the current "
            "year you researching this question."
        )
    elif "weather" in msg:
        return "Look outside!"
    elif "funny activities" in msg:
        return "Why did the newwork administrator get kicked out of a bar? Becuase he kept trying to ping the bartender"
    elif "programmers" in msg and "light bulb" in msg:
        return "None. That’s a hardware issue"
    elif "biggest lie" in msg or ("terms" in msg and "conditions" in msg):
        return 'What’s the biggest lie in the universe? “I have read and agree to the Terms & Conditions.”'
    elif "frozen" in msg or ("let it go" in msg and ("computer" in msg or "company" in msg)):
        return "Why were all the computers in the company frozen? Because they let IT go"
    elif "base 8" in msg or "octal" in msg or ("7 10 11" in msg):
        return "Why don’t jokes work in base 8? Because 7 10 11"
    elif "seal" in msg or "arp" in msg:
        return 'What does a networking seal say? “Arp! Arp! Arp!”'
    elif "it jr" in msg and ("student" in msg or "how many" in msg or "shop" in msg):
        return "11 Students"
    elif "password" in msg and ("strong" in msg or "good" in msg or "safe" in msg or "make" in msg or "create" in msg):
        return (
            "A good password should be long, unique, and hard for someone else to guess. "
            "Try using at least 16 characters. Avoid things like your name, birthday, or \"123456.\" "
            "A password manager can help you create and remember strong passwords."
        )
    else:
        return "I'm still learning!"

# Clear chat button (positioned cleanly above the bottom cover)
if st.button("Clear Chat", key="clear_chat"):
    st.session_state.messages = []
    st.session_state.last_msg_id = None
    st.rerun()

# 3. BOTTOM SECTION: Register & mount component, then handle submissions
simplebot_input = st.components.v2.component(
    "simplebot_input",
    html=CHAT_HTML,
    js=CHAT_JS,
)

result = simplebot_input(
    key="simplebot_input",
    on_submission_change=lambda: None,
)

submission = getattr(result, "submission", None)

if submission and submission.get("text") and submission.get("id") != st.session_state.last_msg_id:
    st.session_state.last_msg_id = submission["id"]
    user_message = submission["text"]
    bot_reply = get_bot_reply(user_message)
    st.session_state.messages.append({"role": "user", "content": user_message})
    st.session_state.messages.append({"role": "assistant", "content": bot_reply})

for item in st.session_state.messages:
    st.chat_message(item["role"]).write(item["content"])

# Gap between the last message and the "SimpleBot" title
st.html('<div style="height: 60px;"></div>')
