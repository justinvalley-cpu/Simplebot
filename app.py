import uuid
import streamlit as st

st.set_page_config(page_title="SimpleBot", page_icon="🤖")
st.title("🤖 SimpleBot")

# Hide/blur the chat input box when a message is submitted (helps dismiss mobile keyboards)
st.html("""
<script>
(function() {
    const doc = window.parent.document;
    doc.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey && e.target.closest('[data-testid="stChatInput"]')) {
            setTimeout(() => {
                const input = doc.querySelector('[data-testid="stChatInput"] textarea, [data-testid="stChatInput"] input');
                if (input) input.blur();
            }, 50);
        }
    }, true);
})();
</script>
""")

# ---------------------------------------------------------------------------
# ADD YOUR QUESTIONS AND ANSWERS HERE
# Format: ("trigger1, trigger2", "Answer")
# - Comma (,) = EITHER trigger matches
# - Plus (+) = ALL parts with + must appear (example: "slow + wifi")
# ---------------------------------------------------------------------------
QA = [
    ("hello, hi", "Hey there! Ready to write some Python?"),
    ("best food", "Pizza is the best food, no other food!"),
    ("how are you", "I'm doing great! Is there anything you would like to ask me?"),
    ("computer + turn on", "Check power cables or charge your laptop first. If it still won't start, ask IT for help."),
    ("slow + computer, slow + pc, slow + laptop", "Restart your PC, close unused apps, check Task Manager, free up disk space, and run updates."),
    ("connect + wifi, join + wifi, connect + network, join + network", "Open Wi-Fi settings, pick your network, enter the password, and click Connect."),
    ("slow + internet, slow + wifi", "Move closer to the router, disconnect unused devices, or restart the router."),
    ("disconnect + internet, dropping + internet, disconnect + wifi, dropping + wifi", "Check signal strength, restart your device, or restart the router."),
    ("wifi + not working, internet + down", "Check Wi-Fi and Airplane Mode, reconnect, and restart the router if needed."),
    ("i hate you", "Woah... Hate is a very strong word... What needs to be improved?"),
    ("install software", "Download from an official app store or browser, then run the installer or open the app."),
    ("recommend + laptop", "Look for a reliable everyday laptop with enough RAM and storage for what you do."),
    ("weather", "Look outside!"),
    ("it jr, student", "11 Students"),
    ("2fa, two factor, mfa", "Two-factor authentication adds a second check—like an authenticator app or code—after your password."),
    ("hacked, compromised, breached", "Change your password right away, sign out of unknown sessions, check recovery settings, and enable 2FA."),
    ("password + strong, password + good, password + safe, password + create", "Use a long, unique password (16+ characters), avoid personal info or common passwords, and use a password manager."),
    ("help", "How may I assist you today?"),
    ("enjoy + it", "IT covers problem-solving, learning new tools, helping people, and building useful systems."),
    ("recommend + it + career", "IT can be a great career if you enjoy solving problems, learning continuously, and helping people with tech."),
    ("why + printer + offline", "Check power/cables, confirm Wi-Fi/IP connectivity, and clear stuck jobs in the print queue."),
    ("network + bar", "Why did the network administrator get kicked out of a bar? Because he kept trying to ping the bartender."),
    ("programmers + light bulb", "None. That’s a hardware issue."),
    ("terms + conditions", 'What’s the biggest lie in the universe? “I have read and agree to the Terms & Conditions.”'),
    ("frozen + company", "Why were all the computers in the company frozen? Because they let IT go."),
    ("base 8, octal, 7 10 11", "Why don’t jokes work in base 8? Because 7 10 11."),
    ("seal + arp", "What does a networking seal say? “Arp! Arp! Arp!”"),
    ("joke", "Why do programmers prefer dark mode? Because light attracts bugs!"),
    ("open + shared + folder + app", "This issue usually happens when someone doesn't have the right permissions or needs approval to access something."),
]


def clean(text: str) -> str:
    words = ["".join(ch for ch in w if ch.isalnum()) for w in text.lower().split()]
    return " " + " ".join(w for w in words if w) + " "


def get_reply(text: str) -> str:
    msg = clean(text)
    for triggers, reply in QA:
        for option in triggers.split(","):
            parts = [f" {' '.join(p.lower().split())} " for p in option.split("+") if p.strip()]
            if parts and all(part in msg for part in parts):
                return reply
    return "I'm still learning!"


def new_chat() -> dict:
    return {"id": str(uuid.uuid4())[:8], "title": "New Chat", "pinned": False, "messages": []}


if "chats" not in st.session_state:
    first = new_chat()
    st.session_state.chats = {first["id"]: first}
    st.session_state.order = [first["id"]]
    st.session_state.active_id = first["id"]

chat = st.session_state.chats[st.session_state.active_id]


def add_msg(text: str) -> None:
    text = text.strip()
    if not text:
        return
    if not chat["messages"] and chat["title"] == "New Chat":
        chat["title"] = text[:32] + ("..." if len(text) > 32 else "")
    chat["messages"].append({"role": "user", "content": text})
    chat["messages"].append({"role": "assistant", "content": get_reply(text)})


with st.sidebar:
    st.subheader("Chats")
    if st.button("+ New Chat", use_container_width=True):
        c = new_chat()
        st.session_state.chats[c["id"]] = c
        st.session_state.order.insert(0, c["id"])
        st.session_state.active_id = c["id"]
        st.rerun()

    search = st.text_input("Search", placeholder="Filter chats...", label_visibility="collapsed").lower().strip()
    ids = sorted(st.session_state.order, key=lambda cid: (not st.session_state.chats[cid]["pinned"], st.session_state.order.index(cid)))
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

    st.divider()
    for sample in ["Why is my internet so slow?", "What makes a strong password?", "How many IT JR students?", "Tell me a joke"]:
        if st.button(sample, key=f"q_{sample}", use_container_width=True):
            add_msg(sample)
            st.rerun()

for msg in chat["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "user" and debug:
            st.caption(f"Normalized: `{clean(msg['content']).strip()}`")

if prompt := st.chat_input("Message SimpleBot"):
    add_msg(prompt)
    st.rerun()
