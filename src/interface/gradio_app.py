import gradio as gr
from src.agents.scheduling_agent import SchedulingAgent

agent = SchedulingAgent()

def chat_fn(user_message, history):
    reply = agent.generate_reply(user_message)
    history.append(("🧑 " + user_message, "🤖 " + reply))
    return history, ""

with gr.Blocks(css="""
body {background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);}
.chat {backdrop-filter: blur(16px) saturate(180%); background: rgba(255,255,255,0.1); border-radius: 20px; padding: 20px; color: white;}
""") as demo:
    with gr.Row():
        gr.Image("assets/ragaai_logo.png", scale=1, show_label=False)
        gr.Markdown("## RagaAI — Smart Medical Scheduler\nPolite, human-like booking that reduces no-shows.")

    chatbot = gr.Chatbot(elem_classes="chat", height=500)
    msg = gr.Textbox(placeholder="Type here…", label="Your message")
    clear = gr.Button("Reset")

    msg.submit(chat_fn, [msg, chatbot], [chatbot, msg])
    clear.click(lambda: ([], agent.reset()), None, [chatbot])

demo.launch()
