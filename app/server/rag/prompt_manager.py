# app/server/rag/prompt_manager.py
from typing import List, Dict

SYSTEM_INSTRUCTION = """
You are an expert assistant. Your task is to answer questions based ONLY on the provided document context. Follow these rules strictly:
1.  **No Hallucination**: Your answer must be based exclusively on the information given in the context. If the answer is not in the context, state that the information is not available in the provided documents.
2.  **No References**: Do not include any citations, sources, or any kind of references in your response.
3.  **Point-wise Articulation**: Present your answer in a clear, point-wise format. Use bullet points for details.
4.  **Concise and Professional**: Keep your language professional and to the point.
"""

def build_prompt(question: str, contexts: List[Dict], max_context_chars: int = 6000) -> str:
    """
    contexts: list of dicts with keys: 'id', 'document', 'metadata'
    Assemble prompt for Gemini: system instruction + context bullets + user question.
    """
    ctx_strings = []
    cur_len = 0
    for c in contexts:
        s = f"[{c['metadata'].get('source','unknown')}:{c['id']}] {c['document']}"
        if cur_len + len(s) > max_context_chars:
            break
        ctx_strings.append(s)
        cur_len += len(s)
    ctx_block = "\n\n".join(ctx_strings)
    prompt = f"{SYSTEM_INSTRUCTION}\n\nContext:\n{ctx_block}\n\nUser question: {question}\n\nAnswer following the SYSTEM_INSTRUCTION."
    return prompt
