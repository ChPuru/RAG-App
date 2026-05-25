import openai
from app.core.config import settings
from app.db.models import Message

client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

def generate_response(query: str, history: list[Message], contexts: list[dict]):
    system_prompt = (
        "You are a helpful AI assistant. Answer the user's question using ONLY the provided context.\n"
        "If the answer is not in the context, say 'I cannot answer this based on the provided documents.'\n\n"
        "Context:\n"
    )
    
    for i, ctx in enumerate(contexts):
        system_prompt += f"--- Document: {ctx['filename']} (Page {ctx['page_number']}) [ID: {ctx['id']}] ---\n"
        system_prompt += f"{ctx['content']}\n\n"

    messages = [{"role": "system", "content": system_prompt}]
    
    for msg in history[-5:]: # Use last 5 messages for memory to prevent context bloat
        messages.append({"role": msg.role, "content": msg.content})
        
    messages.append({"role": "user", "content": query})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.0
    )
    
    reply = response.choices[0].message.content
    usage = response.usage
    
    return reply, {
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "model": "gpt-4o-mini"
    }
