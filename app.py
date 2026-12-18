import json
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
        "pinned": False,
        "messages": [],
        "last_msg_id": None,
        "last_mode_used": None,
    }


def ensure_chat_state() -> None:
    if "chats" not in st.session_state or not st.session_state.chats:
        first_chat = make_chat()
        st.session_state.chats = {first_chat["id"]: first_chat}
        st.session_state.chat_order = [first_chat["id"]]
        st.session_state.active_chat_id = first_chat["id"]
    elif st.session_state.get("active_chat_id") not in st.session_state.chats:
        st.session_state.active_chat_id = st.session_state.chat_order[0]

    for chat in st.session_state.chats.values():
        chat.setdefault("pinned", False)
        chat.setdefault("last_mode_used", None)


ensure_chat_state()
active_chat = st.session_state.chats[st.session_state.active_chat_id]

# 1. TOP SECTION: Title styling, sidebar visibility guard, bottom spacing, auto-scroll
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

/* Keep sidebar visible when expanded while preserving its collapse arrow */
section[data-testid="stSidebar"][aria-expanded="true"] {
    min-width: 280px;
    max-width: 340px;
    visibility: visible;
    transform: none;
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


def get_bot_reply(user_text: str, mode: str = "IT Help") -> tuple[str, str]:
    msg = normalize_msg(user_text)

    if mode == "Jokes Only":
        joke = get_joke_reply(msg)
        return (joke or "Why do programmers prefer dark mode? Because light attracts bugs!"), "Jokes Only"

    if "hello" in msg:
        reply = "Hey there! Ready to write some Python?"
    elif "best food to eat" in msg:
        reply = "Pizza is the best food, no other food!"
    elif "how are you doing" in msg:
        reply = "I'm doing great! Is there anything you would like to ask me?"
    elif "can you answer my it questions" in msg:
        reply = "I will try my best. Though keep in mind I am still learning"
    elif "why won t my computer turn on" in msg or ("computer" in msg and "turn on" in msg):
        reply = (
            "First, make sure your computer is plugged in and getting power. "
            "If you're using a laptop, plug in the charger and let it charge for a little while. "
            "If you're using a desktop, check that all the cables are connected properly. "
            "If it still won't turn on, you might need someone from IT to take a look."
        )
    elif "slow" in msg and ("computer" in msg or "pc" in msg or "laptop" in msg):
        reply = (
            "1. Restart your computer. "
            "2. Close programs you're not using. "
            "3. Open Task Manager (Ctrl + Shift + Esc). "
            "4. Check if any program is using too much CPU or memory. "
            "5. Make sure you have enough free storage. "
            "6. Check for Windows updates. "
            "7. Run a security scan using Windows Security."
        )
    elif ("connect" in msg or "join" in msg) and ("wi fi" in msg or "wifi" in msg or "network" in msg):
        reply = (
            "Click the Wi-Fi icon on your computer and look for the network you want to connect to. "
            "Select it, enter the password if it asks for one, and click Connect. "
            "Once you're connected, you should be good to go."
        )
    elif "slow" in msg and ("internet" in msg or "wi fi" in msg or "wifi" in msg):
        reply = (
            "A few things could be causing this. You might be too far from your router, "
            "or there could be too many devices using the internet at once. "
            "Try moving closer to your router or disconnecting devices you're not using. "
            "Restarting your router might also help."
        )
    elif ("disconnect" in msg or "disconnecting" in msg or "dropping" in msg or "keeps dropping" in msg) and (
        "wi fi" in msg or "wifi" in msg or "internet" in msg
    ):
        reply = (
            "This usually happens when your Wi-Fi signal is weak or there's an issue with the connection. "
            "Try moving closer to your router and restarting your computer. "
            "If it keeps happening, your router or network settings might need to be checked."
        )
    elif "wi fi" in msg or "wifi" in msg or ("internet" in msg and ("not working" in msg or "down" in msg)):
        reply = (
            "Make sure Wi-Fi is enabled on your device and Airplane Mode is turned off. "
            "Try disconnecting and reconnecting to your network. If necessary, restart your router."
        )
    elif "i hate you" in msg:
        reply = "Woah... Hate is a very strong word... What needs to be improved?"
    elif "how do i install software" in msg or "install software" in msg:
        reply = (
            "Open up one of the following you have on your decice: App Store, Play Store, Chrome Store, "
            "MS Store, or open up a web brower and download it from there. STEP 1: Find the software you "
            "want to download. STEP 2: Download the Software. STEP 3: Open your insallation file (only if "
            "your on computer) But on your phone you just need to search for the app on your home screen "
            "of just ap open after it downloads."
        )
    elif "what laptop do you recommend" in msg or ("recommend" in msg and "laptop" in msg):
        reply = (
            "I personally recommend my personal lapTop the Dell Insprion 14 2-in-1 2024 witn Intel Core 5. "
            "It's a good everyday workinng Laptop with 8gigs of ram which is good for a little more tasks "
            "then just basic webrowsing and email. I think it's a great Laptop for the vaule. If you were "
            "getting one today or would recommend getting the last verison of that LapTop for the current "
            "year you researching this question."
        )
    elif "weather" in msg:
        reply = "Look outside!"
    elif "it jr" in msg and ("student" in msg or "how many" in msg or "shop" in msg):
        reply = "11 Students"
    elif (
        ("two factor" in msg or "2fa" in msg or "mfa" in msg or "multi factor" in msg)
        or ("authentication" in msg and ("factor" in msg or "app" in msg or "security key" in msg))
    ):
        reply = (
            "Two-factor authentication (2FA) is an extra security step to keep your account safe. "
            "After entering your password, you'll be asked to verify it's really you—for example, "
            "with a code from an authenticator app, a prompt on your device, or a hardware security key."
        )
    elif (
        ("account" in msg or "email" in msg or "login" in msg)
        and ("hacked" in msg or "compromised" in msg or "breached" in msg or "stolen" in msg)
    ) or ("was i hacked" in msg or "i think i was hacked" in msg):
        reply = (
            "Change your password right away using a device you trust. "
            "Sign out of any devices or sessions you don't recognize, check your recovery email/forwarding settings, "
            "and turn on two-factor authentication. If it's a school or work account, let IT know as soon as possible."
        )
    elif "password" in msg and ("strong" in msg or "good" in msg or "safe" in msg or "make" in msg or "create" in msg):
        reply = (
            "A good password should be long, unique, and hard for someone else to guess. "
            "Try using at least 16 characters. Avoid things like your name, birthday, or \"123456.\" "
            "A password manager can help you create and remember strong passwords."
        )
    else:
        joke = get_joke_reply(msg)
        if joke:
            return joke, "Joke Fallback"
        reply = "I'm still learning!"
    return reply, "IT Help"


def append_turn(chat: dict, user_text: str, mode: str) -> None:
    if not chat["messages"] and chat["title"] == "New Chat":
        short_title = user_text.strip()[:32]
        chat["title"] = short_title + ("..." if len(user_text.strip()) > 32 else "")
    bot_reply, matched_mode = get_bot_reply(user_text, mode=mode)
    chat["last_mode_used"] = matched_mode
    chat["messages"].append({"role": "user", "content": user_text})
    chat["messages"].append({"role": "assistant", "content": bot_reply})


def matches_search(chat: dict, query: str) -> bool:
    q = query.strip().lower()
    if not q:
        return True
    if q in chat["title"].lower():
        return True
    return any(q in m["content"].lower() for m in chat["messages"])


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
        st.toast("Created a new chat.")
        st.rerun()

    if top_cols[1].button("Delete All", key="delete_all_chats", width="stretch"):
        fresh = make_chat()
        st.session_state.chats = {fresh["id"]: fresh}
        st.session_state.chat_order = [fresh["id"]]
        st.session_state.active_chat_id = fresh["id"]
        st.session_state.pending_delete_id = None
        st.session_state.last_deleted_chat = None
        st.toast("Deleted all chats.")
        st.rerun()

    search_query = st.text_input(
        "Search chats",
        placeholder="Filter by title or message...",
        key="chat_search",
        label_visibility="collapsed",
    )

    if st.session_state.last_deleted_chat:
        deleted_chat, deleted_pos = st.session_state.last_deleted_chat
        if st.button(f"Undo delete: {deleted_chat['title']}", key="undo_delete", width="stretch"):
            st.session_state.chats[deleted_chat["id"]] = deleted_chat
            insert_at = min(deleted_pos, len(st.session_state.chat_order))
            st.session_state.chat_order.insert(insert_at, deleted_chat["id"])
            st.session_state.active_chat_id = deleted_chat["id"]
            st.session_state.last_deleted_chat = None
            st.toast("Restored deleted chat.")
            st.rerun()

    ordered_ids = [
        cid for cid in st.session_state.chat_order if st.session_state.chats.get(cid, {}).get("pinned")
    ] + [
        cid for cid in st.session_state.chat_order if not st.session_state.chats.get(cid, {}).get("pinned")
    ]

    visible_ids = [
        cid for cid in ordered_ids if cid in st.session_state.chats and matches_search(st.session_state.chats[cid], search_query)
    ]

    if not visible_ids:
        st.caption("No matching chats.")

    for chat_id in visible_ids:
        chat = st.session_state.chats[chat_id]
        is_active = chat_id == st.session_state.active_chat_id
        pin_prefix = "📌 " if chat.get("pinned") else ""
        active_prefix = "▸ " if is_active else ""
        label = f"{active_prefix}{pin_prefix}{chat['title']}"

        cols = st.columns([0.66, 0.16, 0.18])
        if cols[0].button(label, key=f"open_{chat_id}", width="stretch"):
            st.session_state.active_chat_id = chat_id
            st.session_state.pending_delete_id = None
            st.rerun()

        pin_icon = "📍" if chat.get("pinned") else "☆"
        if cols[1].button(pin_icon, key=f"pin_{chat_id}", help="Pin / unpin chat"):
            chat["pinned"] = not chat.get("pinned", False)
            st.rerun()

        if len(st.session_state.chat_order) > 1:
            if cols[2].button("✕", key=f"del_{chat_id}", help="Delete chat"):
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
                st.toast("Chat deleted.")
                st.rerun()
            if confirm_cols[1].button("Cancel", key=f"cancel_del_{chat_id}", width="stretch"):
                st.session_state.pending_delete_id = None
                st.rerun()

    with st.expander("Manage Chats"):
        new_title = st.text_input(
            "Rename active chat",
            value=active_chat["title"],
            key=f"rename_input_{active_chat['id']}",
        )
        if st.button("Save Title", key="save_chat_title", width="stretch"):
            cleaned_title = new_title.strip()
            if cleaned_title:
                active_chat["title"] = cleaned_title[:60]
                st.toast("Chat renamed.")
                st.rerun()

        backup_payload = json.dumps(
            {
                "chat_order": st.session_state.chat_order,
                "active_chat_id": st.session_state.active_chat_id,
                "chats": st.session_state.chats,
            },
            indent=2,
        )
        st.download_button(
            "Backup All Chats (.json)",
            data=backup_payload,
            file_name="simplebot_backup.json",
            mime="application/json",
            width="stretch",
        )

        uploaded_backup = st.file_uploader(
            "Restore backup (.json)",
            type=["json"],
            key="restore_chats_json",
        )
        if uploaded_backup is not None:
            try:
                data = json.load(uploaded_backup)
                restored_chats = data.get("chats")
                if isinstance(restored_chats, dict) and restored_chats:
                    restored_order = [
                        cid for cid in data.get("chat_order", []) if cid in restored_chats
                    ] + [cid for cid in restored_chats if cid not in data.get("chat_order", [])]
                    st.session_state.chats = restored_chats
                    st.session_state.chat_order = restored_order
                    active_id = data.get("active_chat_id")
                    st.session_state.active_chat_id = (
                        active_id if active_id in restored_chats else restored_order[0]
                    )
                    st.session_state.pending_delete_id = None
                    st.session_state.last_deleted_chat = None
                    st.toast("Restored chats backup.")
                    st.rerun()
                else:
                    st.error("Invalid backup file format.")
            except Exception as exc:
                st.error(f"Could not restore backup: {exc}")

    st.divider()
    st.subheader("Controls")
    if st.button("Clear Chat", key="clear_chat", width="stretch"):
        active_chat["messages"] = []
        active_chat["last_msg_id"] = None
        active_chat["last_mode_used"] = None
        active_chat["title"] = "New Chat"
        st.toast("Cleared active chat.")
        st.rerun()

    bot_mode = st.radio(
        "Bot Mode",
        options=["IT Help", "Jokes Only"],
        key="bot_mode",
    )
    show_debug = st.toggle("Show normalized text", value=False, key="show_debug")

    turns = len(active_chat["messages"]) // 2
    replies = sum(1 for m in active_chat["messages"] if m["role"] == "assistant")
    m_cols = st.columns(2)
    m_cols[0].metric("Turns", turns)
    m_cols[1].metric("Replies", replies)
    if active_chat.get("last_mode_used"):
        st.caption(f"Last match: `{active_chat['last_mode_used']}`")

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
        with st.expander("Copy Transcript"):
            st.code(txt_transcript, language="text")
        last_assistant = next(
            (m["content"] for m in reversed(active_chat["messages"]) if m["role"] == "assistant"),
            None,
        )
        if last_assistant:
            with st.expander("Copy Last Reply"):
                st.code(last_assistant, language="text")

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
            "- 16-char password rules & hacked accounts\n"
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
