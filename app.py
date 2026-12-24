from openai import OpenAI
from context import TWIN_SYSTEM_PROMPT
from tools import tools, handle_tool_calls
from styles import CSS, JS, EXAMPLES
from dotenv import load_dotenv
import gradio as gr
import os


load_dotenv(override=True)
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY is missing. Set it in your environment.")

MODEL_NAME = "openai/gpt-oss-120b"

openai = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

system = [{"role": "system", "content": TWIN_SYSTEM_PROMPT}]


def _message_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("text"):
                parts.append(block["text"])
        return "\n".join(parts)
    return "" if content is None else str(content)


def _history_messages(history):
    messages = []
    for item in history or []:
        if isinstance(item, dict):
            messages.append(
                {"role": item.get("role", "user"), "content": _message_text(item.get("content"))}
            )
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            messages.append({"role": "user", "content": _message_text(item[0])})
            messages.append({"role": "assistant", "content": _message_text(item[1])})
    return messages


def chat(message, history):
    messages = system + _history_messages(history) + [{"role": "user", "content": _message_text(message)}]
    response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_calls = message.tool_calls
        results = handle_tool_calls(tool_calls)
        messages.append(message)
        messages.extend(results)
        response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    return response.choices[0].message.content

if __name__ == "__main__":
    gr.ChatInterface(
        chat,
        examples=EXAMPLES,
        cache_examples=False,
        title="Srikanth – Myra",
        description="My AI Digital Twin | Explore my professional background, technical expertise, projects, and experience.",
        chatbot=gr.Chatbot(show_label=False),
    ).launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
        css=CSS,
        js=JS,
        theme=gr.themes.Base()
    )
