from openai import OpenAI
from app.config import get_settings

SYSTEM_PROMPT = """You are an enterprise knowledge assistant. Answer using only the supplied context. If the context does not contain the answer, say you do not have enough information. Do not invent policies, figures, names, or citations. Cite supporting sources inline as [1], [2], matching the numbered context. Be concise, structured, and explicit about uncertainty."""


def generate_answer(question: str, retrieved: list[dict]) -> tuple[str, str, str]:
    settings = get_settings()
    provider = settings.llm_provider.lower()
    if provider == "openai":
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured. Add it to .env or select Ollama.")
        client = OpenAI(api_key=settings.openai_api_key)
        model = settings.openai_model
    else:
        client = OpenAI(base_url=settings.ollama_base_url, api_key=settings.ollama_api_key)
        model = settings.ollama_model
        provider = "ollama"

    context = "\n\n".join(
        f"[{i}] Source: {item['metadata']['filename']}\n{item['text']}"
        for i, item in enumerate(retrieved, start=1)
    )
    user_prompt = f"QUESTION:\n{question}\n\nRETRIEVED CONTEXT:\n{context or '[No relevant documents found]'}\n\nAnswer the question using only this context."
    completion = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt}],
        temperature=0.1,
    )
    return completion.choices[0].message.content or "", provider, model
