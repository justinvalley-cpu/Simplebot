import uuid
import streamlit as st

st.set_page_config(page_title="SimpleBot", page_icon="🤖")
st.title("🤖 SimpleBot")

# Hide/blur the chat input box when a message is submitted (helps dismiss mobile keyboards)
st.html("""
<script>
(function() {
    const targets = [document];
    try {
        if (window.parent && window.parent.document && window.parent.document !== document) {
            targets.push(window.parent.document);
        }
    } catch (e) {}

    let justSent = false;

    function triggerBlur() {
        justSent = true;
        for (const d of targets) {
            const el = d.querySelector('[data-testid="stChatInput"] textarea, [data-testid="stChatInput"] input');
            if (el) el.blur();
        }
        setTimeout(() => { justSent = false; }, 1200);
    }

    for (const d of targets) {
        d.addEventListener("pointerup", (e) => {
            if (e.target.closest('[data-testid="stChatInput"] button')) {
                setTimeout(triggerBlur, 150);
                setTimeout(triggerBlur, 500);
            }
        }, true);

        d.addEventListener("keydown", (e) => {
            if (e.key === "Enter" && !e.shiftKey && e.target.closest('[data-testid="stChatInput"]')) {
                setTimeout(triggerBlur, 150);
                setTimeout(triggerBlur, 500);
            }
        }, true);

        d.addEventListener("focusin", (e) => {
            if (justSent && e.target.matches('[data-testid="stChatInput"] textarea, [data-testid="stChatInput"] input')) {
                setTimeout(() => e.target.blur(), 50);
            }
        }, true);
    }
})();
</script>
""")

# =====================================================================
# 1. QUESTIONS & ANSWERS
# Format: "what the user types": "how you want it answered"
# =====================================================================
RESPONSES = {
    "hello": "Hey there! Ready to write some Python?",
    "hi": "Hey there! Ready to write some Python?",
    "how are you": "I'm doing great! Is there anything you would like to ask me?",
    "why is my internet so slow?": "Move closer to the router, disconnect unused devices, or restart the router.",
    "what makes a strong password?": "Use a long, unique password (16+ characters), avoid personal info or common passwords, and use a password manager.",
    "how many it jr students?": "11 Students.",
    "tell me a joke": "Why do programmers prefer dark mode? Because light attracts bugs!",
    "why is my computer running slow or freezing?": "You should try Restarting, closing unused apps, checking storage/memory, and installing updates to your device.",
    "where did my deleted or missing file go?": "Check the recycle bin or check your download to see if you accually downloaded the file.",
    "why isn't my email updating?": "Try refreshing the page to see if that works.",
}

SAMPLE_QUESTIONS = [
    "Why is my internet so slow?",
    "What makes a strong password?",
    "How many IT JR students?",
    "Tell me a joke",
]


# =====================================================================
# 2. HELPER FUNCTIONS
# =====================================================================
def clean(text: str) -> str:
    return " ".join(text.lower().strip().split())


def get_reply(text: str) -> str:
    return RESPONSES.get(clean(text), "I'm still learning!")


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
