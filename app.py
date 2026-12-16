import streamlit as st

st.title("🤖 SimpleBot")

message = st.chat_input("Type a message")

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
        response = "I will try my best. Though kepp in mind I am still learning" 
    else:
        response = "I'm still learning!"


    st.chat_message("assistant").write(response)
