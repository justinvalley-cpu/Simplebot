import uuid
import streamlit as st

st.set_page_config(page_title="SimpleBot", page_icon="🤖")
st.title("🤖 SimpleBot")

QA_PAIRS = [
    ("Why is my internet so slow?", "Move closer to the router, disconnect unused devices, or restart the router."),
    ("What makes a strong password?", "Use a long, unique password (16+ characters), avoid personal info or common passwords, and use a password manager."),
    ("How many IT JR students?", "11 Students."),
    ("Tell me a joke", "Why do programmers prefer dark mode? Because light attracts bugs!"),
    ("Hello", "Hey there! Ready to learn some things about your IT related questions?"),
    ("Hi", "Hey there! Ready to talk IT?"),
    ("How are you", "I'm doing great! Is there anything you would like to ask me?"),
    ("Why is my computer running slow or freezing?", "You should try Restarting, closing unused apps, checking storage/memory, and installing updates to your device."),
    ("Where did my deleted or missing file go?", "Check the recycle bin or check your download to see if you accually downloaded the file."),
    ("Why isn't my email updating?", "Try refreshing the page to see if that works."),
    ("What does someone in IT actually do?", "They help people with computer problems, manage networks, fix technical issues, and keep systems running."),
    ("Is IT a good career to get into?", "Yes, especially if you enjoy technology. There are different career paths, like networking, cybersecurity, and technical support."),
    ("What's the hardest part about working in IT?", "Probably figuring out problems you've never seen before and keeping up with new technology."),
    ("Do you need a college degree to work in IT?", "Not always. Some jobs accept certifications and experience instead of a degree."),
    ("What's a good first IT job?", "Help desk technician is a good starting point because you learn how to troubleshoot different computer problems."),
    ("How much do IT workers usually make?", "It depends on the job, location, and experience. Entry-level support jobs generally pay less than experienced networking or cybersecurity positions."),
    ("Is IT hard to learn?", "It can be challenging at first, but it gets easier when you practice and understand how things work."),
    ("What's the difference between IT and computer science?", "IT focuses more on managing and fixing technology, while computer science focuses more on programming and how computers work."),
    ("What skills should I learn before getting an IT job?", "Computer troubleshooting, networking basics, operating systems, cybersecurity basics, and communication skills."),
    ("Can you get an IT job with just certifications?", "Yes, some entry-level positions accept certifications like CompTIA A+, even without a college degree."),
    ("What's the difference between a router and a modem?", "A modem connects your home to your internet provider, while a router connects your devices to your home network."),
    ("Why does my Wi-Fi randomly disconnect?", "It could be weak signal strength, interference, outdated drivers, or problems with your router."),
    ("What's an IP address used for?", "An IP address identifies a device's network connection so data can reach the right destination."),
    ("What's the difference between Ethernet and Wi-Fi?", "Ethernet uses a cable, while Wi-Fi connects devices wirelessly. Ethernet is usually more stable."),
    ("Why is my internet slow even with a good connection?", "Your network might be busy, your internet provider could be having problems, or the website you're using might be slow."),
    ("What does DNS actually do?", "DNS translates website names into IP addresses so your device can find the correct server."),
    ("What's the difference between a switch and a router?", "A switch connects devices within the same network, while a router connects different networks together."),
    ("How do devices communicate over a network?", "They send and receive data in small pieces called packets using networking protocols."),
    ("What's the point of having a subnet?", "A subnet divides a larger network into smaller sections to make it easier to manage and organize."),
    ("Is networking a good career to get into?", "Yes, especially if you enjoy working with routers, switches, servers, and internet connections."),
    ("Why does my computer keep freezing?", "It could be low memory, overheating, software problems, or failing hardware."),
    ("How can I tell if my RAM is going bad?", "You might notice random crashes, blue screens, or programs closing unexpectedly. A memory test can help check for problems."),
    ("What's the difference between an SSD and an HDD?", "An SSD uses flash memory and is usually faster, while an HDD uses spinning disks to store information."),
    ("Why does my computer take forever to start?", "Too many startup programs, a slow storage drive, or background processes could be causing it."),
    ("How do I know if my CPU is overheating?", "Your computer might slow down, shut off unexpectedly, or have fans running loudly. You can check CPU temperatures with monitoring software."),
    ("Why won't my computer connect to the internet?", "It could be a Wi-Fi problem, incorrect network settings, a driver issue, or an internet outage."),
    ("Is 8GB of RAM still enough?", "For basic tasks like browsing and schoolwork, it can be enough. For gaming or heavy multitasking, 16GB or more is usually better."),
    ("What causes Windows to crash?", "Bad drivers, corrupted system files, hardware problems, or software conflicts can cause crashes."),
    ("How do I know if my computer has a virus?", "You might notice unusual pop-ups, unexpected programs, or strange computer behavior. Running a trusted antivirus scan can help."),
    ("What's the first thing I should check when a computer stops working?", "Start with the basics, like checking the power connection, cables, and whether the computer turns on."),
    ("What causes a computer to overheat?", "Dust buildup, blocked air vents, or fans that aren't working properly."),
    ("What should you do if Windows keeps crashing?", "Check for driver issues, Windows updates, overheating, or problems with the hardware."),
    ("What is RAM used for?", "RAM temporarily stores information that your computer needs while programs are running."),
    ("What should you do if Wi-Fi isn't working?", "Make sure Wi-Fi is turned on, restart the router, and check if you're connected to the right network."),
    ("What does an IP address do?", "It gives a device an address on a network so it can send and receive information."),
    ("What does DNS do?", "DNS changes website names into IP addresses so your computer can find them."),
    ("What does DHCP do?", "DHCP automatically gives devices IP addresses and other network settings."),
    ("What command checks network connectivity?", "The ping command checks if your computer can reach another device on a network."),
    ("What should you check if a monitor displays a black screen?", "Check if the monitor is on, the cables are connected, and the correct input is selected."),
    ("What are signs of failing RAM?", "Your computer might randomly crash, freeze, or show memory errors."),
    ("What should you do if a printer isn't printing?", "Check the connection, paper, ink or toner, and make sure nothing is stuck in the print queue."),
    ("What should you do if a keyboard stops working?", "Check if it's plugged in, try another USB port, or test a different keyboard."),
    ("What is phishing?", "Phishing is when someone tries to trick you into giving away passwords or personal information."),
    ("What is malware?", "Malware is harmful software that can damage your computer, steal information, or cause problems."),
    ("What is a firewall?", "A firewall helps protect your computer by controlling what network traffic is allowed through."),
    ("What is multifactor authentication", "MFA adds extra security by making you verify your identity in more than one way."),
    ("What should you do if a computer has malware?", "Disconnect it from the network, let IT know, and follow the proper steps to remove the malware."),
    ("My computer displays a blue screen. What should you do?", "Write down the error code, check for recent changes, and look for problems with drivers or hardware."),
    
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

if "chats" not in st.session_state:
    first = new_chat()
    st.session_state.chats = {first["id"]: first}
    st.session_state.order = [first["id"]]
    st.session_state.active_id = first["id"]

chat = st.session_state.chats[st.session_state.active_id]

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

    st.divider()
    new_name = st.text_input("Rename chat", value=chat["title"], key=f"name_{chat['id']}")
    if st.button("Save Name", use_container_width=True) and new_name.strip():
        chat["title"] = new_name.strip()[:60]
        st.rerun()

    if st.button("Clear Chat", use_container_width=True):
        chat.update({"messages": [], "title": "New Chat"})
        st.rerun()

    if chat["messages"]:
        txt = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in chat["messages"])
        st.download_button("Download Chat (.txt)", data=txt, file_name=f"simplebot_{chat['id']}.txt", use_container_width=True)

    st.divider()
    st.subheader("Try asking")
    for sample in SAMPLE_QUESTIONS:
        if st.button(sample, key=f"q_{sample}", use_container_width=True):
            add_msg(chat, sample)
            st.rerun()

for msg in chat["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("Message SimpleBot"):
    add_msg(chat, prompt)
    st.rerun()
