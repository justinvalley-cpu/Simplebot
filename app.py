import uuid
import streamlit as st

st.set_page_config(page_title="SimpleBot", page_icon="🤖")
st.title("🤖 SimpleBot")

# Hide/blur the chat input box when a message is submitted (helps dismiss mobile keyboards)


# =====================================================================
# 1. QUESTIONS & ANSWERS
# Add ("question", "answer") pairs here.
# Every pair works in chat, and the first 4 appear under "Try asking".
# =====================================================================
QA_PAIRS = [
    ("Why is my internet so slow?", "Move closer to the router, disconnect unused devices, or restart the router."),
    ("What makes a strong password?", "Use a long, unique password (16+ characters), avoid personal info or common passwords, and use a password manager."),
    ("How many IT JR students?", "11 Students."),
    ("Tell me a joke", "Why do programmers prefer dark mode? Because light attracts bugs!"),
    ("Hello", "Hey there! Ready to learn some things about your IT related questions?"),
    ("Hi", "Hey there! Ready to write some Python?"),
    ("How are you", "I'm doing great! Is there anything you would like to ask me?"),
    ("Why is my computer running slow or freezing?", "You should try Restarting, closing unused apps, checking storage/memory, and installing updates to your device."),
    ("Where did my deleted or missing file go?", "Check the recycle bin or check your download to see if you accually downloaded the file."),
    ("Why isn't my email updating?", "Try refreshing the page to see if that works."),
    ("What does someone in IT actually do?", "They help people with computer problems, manage networks, fix technical issues, and keep systems running."),
    ("Is IT a good career to get into?", "Yes, especially if you enjoy technology. There are different career paths, like networking, cybersecurity, and technical support."),
    ("What's the hardest part about working in IT?", "Probably figuring out problems you've never seen before and keeping up with new technology."),
]

SAMPLE_QUESTIONS = [q for q, _ in QA_PAIRS[:4]]


# =====================================================================
# 2. HELPER FUNCTIONS
# =====================================================================
def clean(text: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch.isspace() else " " for ch in text.lower())
    return " ".join(cleaned.split())


RESPONSES = {clean(q): a for q, a in QA_PAIRS}


def get_reply(text: str) -> str:
    cleaned = clean(text)
    if cleaned in RESPONSES:
        return RESPONSES[cleaned]

    # Fallback: match by shared words if most of a known question's words appear
    user_words = set(cleaned.split())
    if not user_words:
        return "I'm still learning!"

    best_answer = None
    best_score = 0.0
    for key, answer in RESPONSES.items():
        key_words = set(key.split())
        if not key_words:
            continue
        overlap = len(user_words & key_words) / len(key_words)
        if overlap >= 0.6 and overlap > best_score:
            best_score = overlap
            best_answer = answer

    return best_answer or "I'm still learning!"


def new_chat() -> dict:
    return {"id": str(uuid.uuid4())[:8], "title": "New Chat", "pinned": False, "messages": []}


def add_msg(chat: dict, text: str) -> None:
    text = text.strip()
    if not text:
        return
    if not chat["messages"] and chat["title"] == "New Chat":
        chat["title"] = text[:32] + ("..." if len(text) > 32 else "")
    chat["messages"].append({"role": "user", "content": text})
    chat["messages"].append({"role": "assistant", "content": get_reply(text)})


# =====================================================================
# 3. SESSION STATE
# =====================================================================
if "chats" not in st.session_state:
    first = new_chat()
    st.session_state.chats = {first["id"]: first}
    st.session_state.order = [first["id"]]
    st.session_state.active_id = first["id"]

chat = st.session_state.chats[st.session_state.active_id]


# =====================================================================
# 4. SIDEBAR (CHATS, ACTIONS & SAMPLE QUESTIONS)
# =====================================================================
with st.sidebar:
    # --- Chat list & search ---
    st.subheader("Chats")
    if st.button("+ New Chat", use_container_width=True):
        c = new_chat()
        st.session_state.chats[c["id"]] = c
        st.session_state.order.insert(0, c["id"])
        st.session_state.active_id = c["id"]
        st.rerun()

    search = st.text_input("Search", placeholder="Filter chats...", label_visibility="collapsed").lower().strip()
    ids = sorted(
        st.session_state.order,
        key=lambda cid: (not st.session_state.chats[cid]["pinned"], st.session_state.order.index(cid)),
    )
    for cid in ids:
        if cid not in st.session_state.chats:
            continue
        item = st.session_state.chats[cid]
        if search and search not in item["title"].lower() and not any(search in m["content"].lower() for m in item["messages"]):
            continue
        mark = f"{'▸ ' if cid == st.session_state.active_id else ''}{'📌 ' if item['pinned'] else ''}"
        c1, c2, c3 = st.columns([0.68, 0.16, 0.16])
        if c1.button(f"{mark}{item['title']}", key=f"open_{cid}", use_container_width=True):
            st.session_state.active_id = cid
            st.rerun()
        if c2.button("📌", key=f"pin_{cid}"):
            item["pinned"] = not item["pinned"]
            st.rerun()
        if len(st.session_state.order) > 1 and c3.button("✕", key=f"del_{cid}"):
            st.session_state.chats.pop(cid)
            st.session_state.order.remove(cid)
            if st.session_state.active_id == cid:
                st.session_state.active_id = st.session_state.order[0]
            st.rerun()

    # --- Chat settings & export ---
    st.divider()
    new_name = st.text_input("Rename chat", value=chat["title"], key=f"name_{chat['id']}")
    if st.button("Save Name", use_container_width=True) and new_name.strip():
        chat["title"] = new_name.strip()[:60]
        st.rerun()

    if st.button("Clear Chat", use_container_width=True):
        chat.update({"messages": [], "title": "New Chat"})
        st.rerun()

    debug = st.toggle("Show normalized text", value=False)
    if chat["messages"]:
        txt = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in chat["messages"])
        st.download_button("Download Chat (.txt)", data=txt, file_name=f"simplebot_{chat['id']}.txt", use_container_width=True)

    # --- Sample prompts ---
    st.divider()
    st.subheader("Try asking")
    for sample in SAMPLE_QUESTIONS:
        if st.button(sample, key=f"q_{sample}", use_container_width=True):
            add_msg(chat, sample)
            st.rerun()


# =====================================================================
# 5. MAIN CHAT WINDOW
# =====================================================================
for msg in chat["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "user" and debug:
            st.caption(f"Normalized: `{clean(msg['content'])}`")

if prompt := st.chat_input("Message SimpleBot"):
    add_msg(chat, prompt)
    st.rerun()
