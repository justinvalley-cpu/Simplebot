import json
import re
import uuid
import streamlit as st

st.set_page_config(page_title="SimpleBot", page_icon="🤖", initial_sidebar_state="expanded")
st.title("🤖 SimpleBot")

# ---------------------------------------------------------------------------
# ADD YOUR QUESTIONS AND ANSWERS HERE
# Each rule is: ( [list of triggers], "reply text" )
# - Use a string like "wifi" to match that word/phrase.
# - Use a tuple like ("slow", "internet") to mean ALL words in the tuple must appear.
# ---------------------------------------------------------------------------
JOKES = [
    (["network", "bar"], "Why did the network administrator get kicked out of a bar? Because he kept trying to ping the bartender."),
    (["programmers", "light bulb"], "None. That’s a hardware issue."),
    (["terms", "conditions", "what is the biggest lie?"], 'What’s the biggest lie in the universe? “I have read and agree to the Terms & Conditions.”'),
    (["frozen", "company"], "Why were all the computers in the company frozen? Because they let IT go."),
    (["base 8", "octal", "7 10 11"], "Why don’t jokes work in base 8? Because 7 10 11."),
    (["seal", "arp"], "What does a networking seal say? “Arp! Arp! Arp!”"),
    (["joke"], "Why do programmers prefer dark mode? Because light attracts bugs!"),
]

IT_REPLIES = [
    (["hello", "hi"], "Hey there! Ready to write some Python?"),
    (["best food"], "Pizza is the best food, no other food!"),
    (["how are you"], "I'm doing great! Is there anything you would like to ask me?"),
    (["computer", "turn on"], "Check power cables or charge your laptop first. If it still won't start, ask IT for help."),
    (["slow", ("computer", "pc", "laptop")], "Restart your PC, close unused apps, check Task Manager, free up disk space, and run updates."),
    ([("connect", "join"), ("wifi", "wi fi", "network")], "Open your Wi-Fi menu, pick the network, enter the password, and click Connect."),
    (["slow", ("internet", "wifi", "wi fi")], "Move closer to the router, disconnect unused devices, or restart the router."),
    ([("disconnect", "disconnecting", "dropping"), ("internet", "wifi", "wi fi")], "Check signal strength, restart your device, or restart the router."),
    ([("wifi", "not working"), ("wi fi", "not working"), ("internet", "down")], "Check that Wi-Fi and Airplane Mode are set right, reconnect, and restart the router if needed."),
    (["i hate you"], "Woah... Hate is a very strong word... What needs to be improved?"),
    (["install software"], "Download from an official app store or browser, then run the installer or open the app."),
    (["recommend", "laptop"], "Look for a reliable everyday laptop with enough RAM and storage for what you do."),
    (["weather"], "Look outside!"),
    (["it jr", "student"], "11 Students"),
    (["2fa", "two factor", "mfa"], "Two-factor authentication adds a second check—like an authenticator app or code—after your password."),
    (["hacked", "compromised", "breached"], "Change your password right away, sign out of unknown sessions, check account recovery settings, and enable 2FA."),
    (["password", ("strong", "good", "safe", "create")], "Use a long, unique password (16+ characters), avoid personal info or common passwords, and use a password manager."),
    (["help"], "How may I assist you today?"),
    (["enjoy", "it"], "IT covers problem-solving, learning new tools, helping people, and building useful systems."),
    ([("recommend", "it", "career")], "IT can be a great career if you enjoy solving problems, learning continuously, and helping people with tech."),
    (["why", "printer", "offline"], "Check power/cables, confirm Wi-Fi/IP connectivity, and clear stuck jobs in the print queue."),
]


# ---------------------------------------------------------------------------
# MATCHING & CHAT HELPERS
# ---------------------------------------------------------------------------
def normalize_msg(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9\s]", " ", text.lower()).split())


def has_phrase(msg: str, phrase: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", msg) is not None


def match_pattern(msg: str, pattern) -> bool:
    if isinstance(pattern, str):
        return has_phrase(msg, pattern)
    if isinstance(pattern, tuple):
        return all(match_pattern(msg, part) for part in pattern)
    return any(match_pattern(msg, part) for part in pattern)


def find_reply(msg: str, rules: list) -> str | None:
    for patterns, reply in rules:
        if any(match_pattern(msg, p) for p in patterns):
            return reply
    return None


def get_bot_reply(user_text: str, mode: str) -> tuple[str, str]:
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


def make_chat(title: str = "New Chat") -> dict:
    return {"id": str(uuid.uuid4())[:8], "title": title, "pinned": False, "messages": [], "last_mode": None}


def reset_chats() -> None:
    first = make_chat()
    st.session_state.chats = {first["id"]: first}
    st.session_state.chat_order = [first["id"]]
    st.session_state.active_chat_id = first["id"]
    st.session_state.pending_delete_id = None
    st.session_state.last_deleted_chat = None


def add_turn(chat: dict, user_text: str, mode: str) -> None:
    clean = user_text.strip()
    if not clean:
        return
    if not chat["messages"] and chat["title"] == "New Chat":
        chat["title"] = clean[:32] + ("..." if len(clean) > 32 else "")
    reply, matched_mode = get_bot_reply(clean, mode)
    chat["last_mode"] = matched_mode
    chat["messages"].append({"role": "user", "content": clean})
    chat["messages"].append({"role": "assistant", "content": reply})


# ---------------------------------------------------------------------------
# INITIALIZE STATE
# ---------------------------------------------------------------------------
if "chats" not in st.session_state or not st.session_state.chats:
    reset_chats()

active_chat = st.session_state.chats[st.session_state.active_chat_id]


# ---------------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------------
with st.sidebar:
    st.subheader("Chats")
    c1, c2 = st.columns(2)
    if c1.button("+ New Chat", use_container_width=True):
        new_chat = make_chat()
        st.session_state.chats[new_chat["id"]] = new_chat
        st.session_state.chat_order.insert(0, new_chat["id"])
        st.session_state.active_chat_id = new_chat["id"]
        st.session_state.pending_delete_id = None
        st.rerun()

    if c2.button("Delete All", use_container_width=True):
        reset_chats()
        st.rerun()

    query = st.text_input("Search chats", placeholder="Filter by title or message...", label_visibility="collapsed").strip().lower()

    if st.session_state.last_deleted_chat:
        deleted_chat, deleted_pos = st.session_state.last_deleted_chat
        if st.button(f"Undo delete: {deleted_chat['title']}", use_container_width=True):
            st.session_state.chats[deleted_chat["id"]] = deleted_chat
            st.session_state.chat_order.insert(min(deleted_pos, len(st.session_state.chat_order)), deleted_chat["id"])
            st.session_state.active_chat_id = deleted_chat["id"]
            st.session_state.last_deleted_chat = None
            st.rerun()

    ordered_ids = sorted(
        [cid for cid in st.session_state.chat_order if cid in st.session_state.chats],
        key=lambda cid: (not st.session_state.chats[cid]["pinned"], st.session_state.chat_order.index(cid)),
    )
    visible_ids = [
        cid for cid in ordered_ids
        if not query
        or query in st.session_state.chats[cid]["title"].lower()
        or any(query in m["content"].lower() for m in st.session_state.chats[cid]["messages"])
    ]

    for chat_id in visible_ids:
        chat = st.session_state.chats[chat_id]
        prefix = f"{'▸ ' if chat_id == st.session_state.active_chat_id else ''}{'📌 ' if chat['pinned'] else ''}"
        cols = st.columns([0.66, 0.16, 0.18])
        if cols[0].button(f"{prefix}{chat['title']}", key=f"open_{chat_id}", use_container_width=True):
            st.session_state.active_chat_id = chat_id
            st.session_state.pending_delete_id = None
            st.rerun()
        if cols[1].button("📍" if chat["pinned"] else "☆", key=f"pin_{chat_id}"):
            chat["pinned"] = not chat["pinned"]
            st.rerun()
        if len(st.session_state.chat_order) > 1 and cols[2].button("✕", key=f"del_{chat_id}"):
            st.session_state.pending_delete_id = None if st.session_state.pending_delete_id == chat_id else chat_id
            st.rerun()

        if st.session_state.pending_delete_id == chat_id:
            d1, d2 = st.columns(2)
            if d1.button("Confirm", key=f"confirm_{chat_id}", use_container_width=True):
                pos = st.session_state.chat_order.index(chat_id)
                st.session_state.last_deleted_chat = (st.session_state.chats.pop(chat_id), pos)
                st.session_state.chat_order.remove(chat_id)
                if st.session_state.active_chat_id == chat_id:
                    st.session_state.active_chat_id = st.session_state.chat_order[0]
                st.session_state.pending_delete_id = None
                st.rerun()
            if d2.button("Cancel", key=f"cancel_{chat_id}", use_container_width=True):
                st.session_state.pending_delete_id = None
                st.rerun()

    with st.expander("Manage Chats"):
        new_title = st.text_input("Rename active chat", value=active_chat["title"], key=f"rename_{active_chat['id']}")
        if st.button("Save Title", use_container_width=True) and new_title.strip():
            active_chat["title"] = new_title.strip()[:60]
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
            use_container_width=True,
        )

    st.divider()
    st.subheader("Controls")
    if st.button("Clear Chat", use_container_width=True):
        active_chat.update({"messages": [], "last_mode": None, "title": "New Chat"})
        st.rerun()

    bot_mode = st.radio("Bot Mode", options=["IT Help", "Jokes Only"])
    show_debug = st.toggle("Show normalized text", value=False)

    turns = len(active_chat["messages"]) // 2
    replies = sum(1 for m in active_chat["messages"] if m["role"] == "assistant")
    m1, m2 = st.columns(2)
    m1.metric("Turns", turns)
    m2.metric("Replies", replies)
    if active_chat.get("last_mode"):
        st.caption(f"Last match: `{active_chat['last_mode']}`")

    if active_chat["messages"]:
        txt = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in active_chat["messages"])
        md = "\n\n".join(f"**{m['role'].title()}:** {m['content']}" for m in active_chat["messages"])
        st.download_button("Download Chat (.txt)", data=txt, file_name=f"simplebot_{active_chat['id']}.txt", use_container_width=True)
        st.download_button("Download Chat (.md)", data=md, file_name=f"simplebot_{active_chat['id']}.md", use_container_width=True)
        with st.expander("Copy Transcript"):
            st.code(txt, language="text")
        last_reply = next((m["content"] for m in reversed(active_chat["messages"]) if m["role"] == "assistant"), None)
        if last_reply:
            with st.expander("Copy Last Reply"):
                st.code(last_reply, language="text")

    st.divider()
    st.subheader("Try asking")
    for sample in ["Why is my internet so slow?", "What makes a strong password?", "How many IT JR students?", "Tell me a joke"]:
        if st.button(sample, key=f"sample_{sample}", use_container_width=True):
            add_turn(active_chat, sample, bot_mode)
            st.rerun()


# ---------------------------------------------------------------------------
# MAIN CHAT AREA
# ---------------------------------------------------------------------------
for msg in active_chat["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "user" and show_debug:
            st.caption(f"Normalized: `{normalize_msg(msg['content'])}`")

prompt = st.chat_input("Message SimpleBot")
if prompt:
    add_turn(active_chat, prompt, bot_mode)
    st.rerun()
