import re
import uuid
import streamlit as st

st.set_page_config(
    page_title="SimpleBot",
    page_icon="🤖",
    initial_sidebar_state="expanded",
)

st.title("🤖 SimpleBot")


def make_chat(title: str = "New Chat") -> dict:
    return {
        "id": str(uuid.uuid4())[:8],
        "title": title,
        "messages": [],
        "last_msg_id": None,
    }


def ensure_chat_state() -> None:
    if "chats" not in st.session_state or not st.session_state.chats:
        first_chat = make_chat()
        st.session_state.chats = {first_chat["id"]: first_chat}
        st.session_state.chat_order = [first_chat["id"]]
        st.session_state.active_chat_id = first_chat["id"]
    elif st.session_state.get("active_chat_id") not in st.session_state.chats:
        st.session_state.active_chat_id = st.session_state.chat_order[0]


ensure_chat_state()
active_chat = st.session_state.chats[st.session_state.active_chat_id]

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
    if (!input || !button) return;

    let seq = 0;

    function sendMessage() {
        const text = input.value.trim();
        if (!text) return;

        input.value = "";
        seq += 1;

        setTriggerValue("submission", {
            text: text,
            id: `${Date.now()}-${seq}`
        });

        requestAnimationFrame(() => {
            input.focus({ preventScroll: true });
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


def normalize_msg(user_text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", user_text.lower())
    return " ".join(cleaned.split())


def get_joke_reply(msg: str) -> str | None:
    if "funny activities" in msg or ("network" in msg and "bar" in msg):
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
    elif "joke" in msg:
        return "Why do programmers prefer dark mode? Because light attracts bugs!"
    return None


def get_bot_reply(user_text: str, mode: str = "IT Help") -> str:
    msg = normalize_msg(user_text)

    if mode == "Jokes Only":
        joke = get_joke_reply(msg)
        return joke or "Why do programmers prefer dark mode? Because light attracts bugs!"

    if "hello" in msg:
        return "Hey there! Ready to write some Python?"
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
    elif "it jr" in msg and ("student" in msg or "how many" in msg or "shop" in msg):
        return "11 Students"
    elif "password" in msg and ("strong" in msg or "good" in msg or "safe" in msg or "make" in msg or "create" in msg):
        return (
            "A good password should be long, unique, and hard for someone else to guess. "
            "Try using at least 16 characters. Avoid things like your name, birthday, or \"123456.\" "
            "A password manager can help you create and remember strong passwords."
        )
    else:
        joke = get_joke_reply(msg)
        if joke:
            return joke
        return "I'm still learning!"


def append_turn(chat: dict, user_text: str, mode: str) -> None:
    if not chat["messages"]:
        short_title = user_text.strip()[:32]
        chat["title"] = short_title + ("..." if len(user_text.strip()) > 32 else "")
    bot_reply = get_bot_reply(user_text, mode=mode)
    chat["messages"].append({"role": "user", "content": user_text})
    chat["messages"].append({"role": "assistant", "content": bot_reply})


with st.sidebar:
    st.subheader("Chats")
    if "pending_delete_id" not in st.session_state:
        st.session_state.pending_delete_id = None
    if "last_deleted_chat" not in st.session_state:
        st.session_state.last_deleted_chat = None

    top_cols = st.columns([0.65, 0.35])
    if top_cols[0].button("+ New Chat", key="new_chat", width="stretch"):
        new_chat = make_chat()
        st.session_state.chats[new_chat["id"]] = new_chat
        st.session_state.chat_order.insert(0, new_chat["id"])
        st.session_state.active_chat_id = new_chat["id"]
        st.session_state.pending_delete_id = None
        st.rerun()

    if top_cols[1].button("Delete All", key="delete_all_chats", width="stretch"):
        fresh = make_chat()
        st.session_state.chats = {fresh["id"]: fresh}
        st.session_state.chat_order = [fresh["id"]]
        st.session_state.active_chat_id = fresh["id"]
        st.session_state.pending_delete_id = None
        st.session_state.last_deleted_chat = None
        st.rerun()

    if st.session_state.last_deleted_chat:
        deleted_chat, deleted_pos = st.session_state.last_deleted_chat
        if st.button(f"Undo delete: {deleted_chat['title']}", key="undo_delete", width="stretch"):
            st.session_state.chats[deleted_chat["id"]] = deleted_chat
            insert_at = min(deleted_pos, len(st.session_state.chat_order))
            st.session_state.chat_order.insert(insert_at, deleted_chat["id"])
            st.session_state.active_chat_id = deleted_chat["id"]
            st.session_state.last_deleted_chat = None
            st.rerun()

    for chat_id in list(st.session_state.chat_order):
        chat = st.session_state.chats.get(chat_id)
        if not chat:
            continue
        is_active = chat_id == st.session_state.active_chat_id
        label = f"▸ {chat['title']}" if is_active else chat["title"]
        cols = st.columns([0.82, 0.18])
        if cols[0].button(label, key=f"open_{chat_id}", width="stretch"):
            st.session_state.active_chat_id = chat_id
            st.session_state.pending_delete_id = None
            st.rerun()

        if len(st.session_state.chat_order) > 1:
            if cols[1].button("✕", key=f"del_{chat_id}", help="Delete chat"):
                st.session_state.pending_delete_id = (
                    None if st.session_state.pending_delete_id == chat_id else chat_id
                )
                st.rerun()

        if st.session_state.pending_delete_id == chat_id:
            confirm_cols = st.columns([0.5, 0.5])
            if confirm_cols[0].button("Confirm", key=f"confirm_del_{chat_id}", width="stretch"):
                idx = st.session_state.chat_order.index(chat_id)
                st.session_state.last_deleted_chat = (st.session_state.chats.pop(chat_id), idx)
                st.session_state.chat_order.remove(chat_id)
                if st.session_state.active_chat_id == chat_id:
                    st.session_state.active_chat_id = st.session_state.chat_order[0]
                st.session_state.pending_delete_id = None
                st.rerun()
            if confirm_cols[1].button("Cancel", key=f"cancel_del_{chat_id}", width="stretch"):
                st.session_state.pending_delete_id = None
                st.rerun()

    st.divider()
    st.subheader("Controls")
    if st.button("Clear Chat", key="clear_chat", width="stretch"):
        active_chat["messages"] = []
        active_chat["last_msg_id"] = None
        active_chat["title"] = "New Chat"
        st.rerun()

    bot_mode = st.radio(
        "Bot Mode",
        options=["IT Help", "Jokes Only"],
        key="bot_mode",
    )
    show_debug = st.toggle("Show normalized text", value=False, key="show_debug")

    turns = len(active_chat["messages"]) // 2
    st.metric("Conversation Turns", turns)

    if active_chat["messages"]:
        txt_transcript = "\n".join(
            f"{m['role'].upper()}: {m['content']}" for m in active_chat["messages"]
        )
        md_transcript = "\n\n".join(
            f"**{m['role'].title()}:** {m['content']}" for m in active_chat["messages"]
        )
        st.download_button(
            "Download Chat (.txt)",
            data=txt_transcript,
            file_name=f"simplebot_{active_chat['id']}.txt",
            mime="text/plain",
            width="stretch",
        )
        st.download_button(
            "Download Chat (.md)",
            data=md_transcript,
            file_name=f"simplebot_{active_chat['id']}.md",
            mime="text/markdown",
            width="stretch",
        )

    st.divider()
    st.subheader("Try asking")
    for sample in [
        "Why is my internet so slow?",
        "What makes a strong password?",
        "How many IT JR students?",
        "Tell me a joke",
    ]:
        if st.button(sample, key=f"sample_{sample}", width="stretch"):
            append_turn(active_chat, sample, mode=bot_mode)
            st.rerun()

    with st.expander("Topics I know"):
        st.markdown(
            "- Computer won't turn on / slow PC\n"
            "- Connect to Wi-Fi / dropping / slow / down\n"
            "- Install software & laptop pick\n"
            "- 16-char password rules\n"
            "- IT JR student count & IT jokes"
        )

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
sub_id = submission.get("id") if isinstance(submission, dict) else None
sub_text = (submission.get("text") or "").strip() if isinstance(submission, dict) else ""

if sub_text and sub_id and sub_id != active_chat["last_msg_id"]:
    active_chat["last_msg_id"] = sub_id
    append_turn(active_chat, sub_text, mode=st.session_state.get("bot_mode", "IT Help"))

for item in active_chat["messages"]:
    with st.chat_message(item["role"]):
        st.write(item["content"])
        if item["role"] == "user" and st.session_state.get("show_debug"):
            st.caption(f"Normalized: `{normalize_msg(item['content'])}`")

# Gap between the last message and the "SimpleBot" title
st.html('<div style="height: 60px;"></div>')
