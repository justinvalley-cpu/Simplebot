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

JOKES = [
    (["funny activities", ("network", "bar")], "Why did the network administrator get kicked out of a bar? Because he kept trying to ping the bartender."),
    ([("programmers", "light bulb")], "None. That’s a hardware issue."),
    (["biggest lie", ("terms", "conditions")], 'What’s the biggest lie in the universe? “I have read and agree to the Terms & Conditions.”'),
    (["frozen", ("let it go", ("computer", "company"))], "Why were all the computers in the company frozen? Because they let IT go."),
    (["base 8", "octal", "7 10 11"], "Why don’t jokes work in base 8? Because 7 10 11."),
    (["seal", "arp"], "What does a networking seal say? “Arp! Arp! Arp!”"),
    (["joke"], "Why do programmers prefer dark mode? Because light attracts bugs!"),
]

IT_REPLIES = [
    (["hello"], "Hey there! Ready to write some Python?"),
    (["best food to eat"], "Pizza is the best food, no other food!"),
    (["how are you doing"], "I'm doing great! Is there anything you would like to ask me?"),
    (["can you answer my it questions"], "I will try my best. Though keep in mind I am still learning."),
    (
        ["why won t my computer turn on", ("computer", "turn on")],
        "First, make sure your computer is plugged in and getting power. If you're using a laptop, plug in the charger and let it charge for a little while. If you're using a desktop, check that all the cables are connected properly. If it still won't turn on, you might need someone from IT to take a look.",
    ),
    (
        [("slow", ("computer", "pc", "laptop"))],
        "1. Restart your computer. 2. Close programs you're not using. 3. Open Task Manager (Ctrl + Shift + Esc). 4. Check if any program is using too much CPU or memory. 5. Make sure you have enough free storage. 6. Check for Windows updates. 7. Run a security scan using Windows Security.",
    ),
    (
        [(("connect", "join"), ("wi fi", "wifi", "network"))],
        "Click the Wi-Fi icon on your computer and look for the network you want to connect to. Select it, enter the password if it asks for one, and click Connect. Once you're connected, you should be good to go.",
    ),
    (
        [("slow", ("internet", "wi fi", "wifi"))],
        "A few things could be causing this. You might be too far from your router, or there could be too many devices using the internet at once. Try moving closer to your router or disconnecting devices you're not using. Restarting your router might also help.",
    ),
    (
        [(("disconnect", "disconnecting", "dropping", "keeps dropping"), ("wi fi", "wifi", "internet"))],
        "This usually happens when your Wi-Fi signal is weak or there's an issue with the connection. Try moving closer to your router and restarting your computer. If it keeps happening, your router or network settings might need to be checked.",
    ),
    (
        [
            ("wi fi", "not working"),
            ("wifi", "not working"),
            ("wi fi", "down"),
            ("wifi", "down"),
            ("internet", ("not working", "down")),
        ],
        "Make sure Wi-Fi is enabled on your device and Airplane Mode is turned off. Try disconnecting and reconnecting to your network. If necessary, restart your router.",
    ),
    (["i hate you"], "Woah... Hate is a very strong word... What needs to be improved?"),
    (
        ["how do i install software", "install software"],
        "Open up one of the following you have on your device: App Store, Play Store, Chrome Store, MS Store, or open up a web browser and download it from there. STEP 1: Find the software you want to download. STEP 2: Download the Software. STEP 3: Open your installation file (only if you're on computer), or open the app from your home screen/app list on your phone.",
    ),
    (
        ["what laptop do you recommend", ("recommend", "laptop")],
        "I personally recommend my personal laptop, the Dell Inspiron 14 2-in-1 2024 with Intel Core 5. It's a good everyday working laptop with 8 gigs of RAM for a little more than basic browsing and email. If buying today, consider the latest version of that model for the current year.",
    ),
    (["weather"], "Look outside!"),
    ([("it jr", ("student", "how many", "shop"))], "11 Students"),
    (
        ["two factor", "2fa", "mfa", "multi factor", ("authentication", ("factor", "app", "security key"))],
        "Two-factor authentication (2FA) is an extra security step to keep your account safe. After entering your password, you'll be asked to verify it's really you—for example, with a code from an authenticator app, a prompt on your device, or a hardware security key.",
    ),
    (
        [(("account", "email", "login"), ("hacked", "compromised", "breached", "stolen")), "was i hacked", "i think i was hacked"],
        "Change your password right away using a device you trust. Sign out of any devices or sessions you don't recognize, check your recovery email/forwarding settings, and turn on two-factor authentication. If it's a school or work account, let IT know as soon as possible.",
    ),
    (
        [("password", ("strong", "good", "safe", "make", "create"))],
        'A good password should be long, unique, and hard for someone else to guess. Try using at least 16 characters. Avoid things like your name, birthday, or "123456." A password manager can help you create and remember strong passwords.',
    ),
    (["help"], "How may I assist you today?"),
    (
        [("enjoy", ("it", "what is there", "about"))],
        "There are many things to enjoy about Information Technology: Creative Problem-Solving, Continuous Learning, Impact and Innovation, Collaboration and Networking, Flexibility and Remote Work, Small Daily Jobs, Personal Growth and Confidence, Exploration and Experimentation.",
    ),
    (
        [("do you", ("recommend", "it", "as a career"))],
        "Yes, I personally recommend Information Technology, because I really enjoy doing it myself, and my favorite part about it is being able to help people who don't know how to configure settings on their devices, setting new devices up for them, or just having a question I can answer for them. I really feel I make a difference when I help people out when it comes to Information Technology related issues.",
    ),
    (
        ["why", "is", "my", "printer", "offline"],
        "Check power/cables, confirm Wi-Fi/IP connectivity, and clear stuck jobs in the print queue.",
    ),
]

def make_chat(title: str = "New Chat") -> dict:
    return {
        "id": str(uuid.uuid4())[:8],
        "title": title,
        "pinned": False,
        "messages": [],
        "last_msg_id": None,
        "last_mode_used": None,
    }


def reset_chats(chats: dict | None = None, order: list | None = None, active_id: str | None = None) -> None:
    if not chats:
        first = make_chat()
        chats = {first["id"]: first}
        order = [first["id"]]
        active_id = first["id"]
    order = [cid for cid in (order or []) if cid in chats] + [cid for cid in chats if cid not in (order or [])]
    st.session_state.chats = chats
    st.session_state.chat_order = order
    st.session_state.active_chat_id = active_id if active_id in chats else order[0]
    st.session_state.pending_delete_id = None
    st.session_state.last_deleted_chat = None
    for chat in st.session_state.chats.values():
        chat.setdefault("pinned", False)
        chat.setdefault("last_mode_used", None)


def match_rule(msg: str, pattern) -> bool:
    if isinstance(pattern, str):
        return pattern in msg
    if isinstance(pattern, tuple):
        return all(match_rule(msg, part) for part in pattern)
    return any(match_rule(msg, part) for part in pattern)


def find_reply(msg: str, rules: list) -> str | None:
    for patterns, reply in rules:
        if any(match_rule(msg, p) for p in patterns):
            return reply
    return None


def normalize_msg(user_text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9\s]", " ", user_text.lower()).split())


def get_bot_reply(user_text: str, mode: str = "IT Help") -> tuple[str, str]:
    msg = normalize_msg(user_text)
    joke = find_reply(msg, JOKES)
    if mode == "Jokes Only":
        return joke or JOKES[-1][1], "Jokes Only"
    reply = find_reply(msg, IT_REPLIES)
    if reply:
        return reply, "IT Help"
    if joke:
        return joke, "Joke Fallback"
    return "I'm still learning!", "IT Help"


def append_turn(chat: dict, user_text: str, mode: str) -> None:
    clean = user_text.strip()
    if not chat["messages"] and chat["title"] == "New Chat":
        chat["title"] = clean[:32] + ("..." if len(clean) > 32 else "")
    reply, matched_mode = get_bot_reply(user_text, mode=mode)
    chat["last_mode_used"] = matched_mode
    chat["messages"].extend([
        {"role": "user", "content": user_text},
        {"role": "assistant", "content": reply},
    ])


if "chats" not in st.session_state or not st.session_state.chats:
    reset_chats()
active_chat = st.session_state.chats[st.session_state.active_chat_id]

st.html("""
<style>
h1 {
    position: fixed; top: 72%; left: 50%; transform: translate(-50%, -50%);
    text-align: center; width: 100%; margin: 0; z-index: 20;
}
section[data-testid="stSidebar"][aria-expanded="true"] {
    min-width: 280px; max-width: 340px; visibility: visible; transform: none;
}
.bottom-cover {
    position: fixed; top: 66%; left: 0; width: 100%; height: 34%;
    background: var(--background-color, #0e1117); z-index: 15; pointer-events: none;
}
.stMainBlockContainer { padding-bottom: 42vh; }
</style>
<div class="bottom-cover"></div>
<script>
(function() {
    const main = document.querySelector(".stMain") || document.documentElement;
    const container = document.querySelector(".stMainBlockContainer");
    if (!main || !container) return;
    let lastCount = 0;
    const scrollBottom = () => { main.scrollTop = main.scrollHeight; };
    new MutationObserver(() => {
        const count = container.querySelectorAll('[data-testid="stChatMessage"]').length;
        if (count > lastCount) {
            lastCount = count;
            requestAnimationFrame(() => { scrollBottom(); setTimeout(scrollBottom, 120); });
        }
    }).observe(container, { childList: true, subtree: true });
})();
</script>
""")

CHAT_HTML = """
<div style="position: fixed; top: 85%; left: 50%; transform: translate(-50%, -50%); width: 90%; max-width: 500px; display: flex; gap: 6px; align-items: center; z-index: 25;">
    <input id="chatbox" type="text" placeholder="Message SimpleBot" style="flex: 1; min-width: 0; text-align: left; padding: 14px 18px; border-radius: 10px;">
    <button id="send" type="button" style="padding: 14px 18px; border-radius: 10px; cursor: pointer; flex-shrink: 0;">↑</button>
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
        setTriggerValue("submission", { text, id: `${Date.now()}-${seq}` });
        requestAnimationFrame(() => input.focus({ preventScroll: true }));
    }
    button.addEventListener("click", sendMessage);
    input.addEventListener("keydown", (e) => {
        if (e.key === "Enter") { e.preventDefault(); sendMessage(); }
    });
}
"""

with st.sidebar:
    st.subheader("Chats")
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
        reset_chats()
        st.toast("Deleted all chats.")
        st.rerun()

    q = st.text_input("Search chats", placeholder="Filter by title or message...", key="chat_search", label_visibility="collapsed").strip().lower()

    if st.session_state.last_deleted_chat:
        deleted_chat, deleted_pos = st.session_state.last_deleted_chat
        if st.button(f"Undo delete: {deleted_chat['title']}", key="undo_delete", width="stretch"):
            st.session_state.chats[deleted_chat["id"]] = deleted_chat
            st.session_state.chat_order.insert(min(deleted_pos, len(st.session_state.chat_order)), deleted_chat["id"])
            st.session_state.active_chat_id = deleted_chat["id"]
            st.session_state.last_deleted_chat = None
            st.toast("Restored deleted chat.")
            st.rerun()

    ordered_ids = sorted(
        [cid for cid in st.session_state.chat_order if cid in st.session_state.chats],
        key=lambda cid: (not st.session_state.chats[cid].get("pinned", False), st.session_state.chat_order.index(cid)),
    )
    visible_ids = [
        cid for cid in ordered_ids
        if not q or q in st.session_state.chats[cid]["title"].lower()
        or any(q in m["content"].lower() for m in st.session_state.chats[cid]["messages"])
    ]
    if not visible_ids:
        st.caption("No matching chats.")

    for chat_id in visible_ids:
        chat = st.session_state.chats[chat_id]
        pinned = bool(chat.get("pinned"))
        prefix = f"{'▸ ' if chat_id == st.session_state.active_chat_id else ''}{'📌 ' if pinned else ''}"
        cols = st.columns([0.66, 0.16, 0.18])
        if cols[0].button(f"{prefix}{chat['title']}", key=f"open_{chat_id}", width="stretch"):
            st.session_state.active_chat_id = chat_id
            st.session_state.pending_delete_id = None
            st.rerun()
        if cols[1].button("📍" if pinned else "☆", key=f"pin_{chat_id}", help="Pin / unpin chat"):
            chat["pinned"] = not pinned
            st.rerun()
        if len(st.session_state.chat_order) > 1 and cols[2].button("✕", key=f"del_{chat_id}", help="Delete chat"):
            st.session_state.pending_delete_id = None if st.session_state.pending_delete_id == chat_id else chat_id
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
        new_title = st.text_input("Rename active chat", value=active_chat["title"], key=f"rename_input_{active_chat['id']}")
        if st.button("Save Title", key="save_chat_title", width="stretch") and new_title.strip():
            active_chat["title"] = new_title.strip()[:60]
            st.toast("Chat renamed.")
            st.rerun()

        st.download_button(
            "Backup All Chats (.json)",
            data=json.dumps({
                "chat_order": st.session_state.chat_order,
                "active_chat_id": st.session_state.active_chat_id,
                "chats": st.session_state.chats,
            }, indent=2),
            file_name="simplebot_backup.json",
            mime="application/json",
            width="stretch",
        )
        uploaded = st.file_uploader("Restore backup (.json)", type=["json"], key="restore_chats_json")
        if uploaded is not None:
            try:
                data = json.load(uploaded)
                restored = data.get("chats")
                if isinstance(restored, dict) and restored:
                    reset_chats(restored, data.get("chat_order"), data.get("active_chat_id"))
                    st.toast("Restored chats backup.")
                    st.rerun()
                st.error("Invalid backup file format.")
            except Exception as exc:
                st.error(f"Could not restore backup: {exc}")

    st.divider()
    st.subheader("Controls")
    if st.button("Clear Chat", key="clear_chat", width="stretch"):
        active_chat.update({"messages": [], "last_msg_id": None, "last_mode_used": None, "title": "New Chat"})
        st.toast("Cleared active chat.")
        st.rerun()

    bot_mode = st.radio("Bot Mode", options=["IT Help", "Jokes Only"], key="bot_mode")
    show_debug = st.toggle("Show normalized text", value=False, key="show_debug")

    turns = len(active_chat["messages"]) // 2
    replies = sum(1 for m in active_chat["messages"] if m["role"] == "assistant")
    m_cols = st.columns(2)
    m_cols[0].metric("Turns", turns)
    m_cols[1].metric("Replies", replies)
    if active_chat.get("last_mode_used"):
        st.caption(f"Last match: `{active_chat['last_mode_used']}`")

    if active_chat["messages"]:
        txt = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in active_chat["messages"])
        md = "\n\n".join(f"**{m['role'].title()}:** {m['content']}" for m in active_chat["messages"])
        st.download_button("Download Chat (.txt)", data=txt, file_name=f"simplebot_{active_chat['id']}.txt", mime="text/plain", width="stretch")
        st.download_button("Download Chat (.md)", data=md, file_name=f"simplebot_{active_chat['id']}.md", mime="text/markdown", width="stretch")
        with st.expander("Copy Transcript"):
            st.code(txt, language="text")
        last_assistant = next((m["content"] for m in reversed(active_chat["messages"]) if m["role"] == "assistant"), None)
        if last_assistant:
            with st.expander("Copy Last Reply"):
                st.code(last_assistant, language="text")

    st.divider()
    st.subheader("Try asking")
    for sample in ["Why is my internet so slow?", "What makes a strong password?", "How many IT JR students?", "Tell me a joke"]:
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

simplebot_input = st.components.v2.component("simplebot_input", html=CHAT_HTML, js=CHAT_JS)
result = simplebot_input(key="simplebot_input", on_submission_change=lambda: None)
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

st.html('<div style="height: 60px;"></div>')
