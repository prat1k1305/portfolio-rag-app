# app/server/rag/gemini_adapter.py
from typing import Dict, Any, Iterator
from google import genai
import re
from app.server.config import configDict

geminiConfig = configDict.get("geminisetting", {})

# Get API key from environment variable or config
API_KEY = geminiConfig.get("api_key")
client = genai.Client(vertexai=True, api_key=API_KEY)

def gemini_generate_rest(prompt: str) -> Dict[str, Any]:
    """
    Use Gemini client for content generation with API key authentication and explicit model selection.
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.to_dict() if hasattr(response, 'to_dict') else dict(response)


def _clean_text(text: str) -> str:
    """
    Normalize Gemini output by removing bracketed page refs and other artifacts,
    deduping repeated headers, and collapsing duplicated adjacent lines.
    """
    s = text
    # Remove bracketed citations containing unknown:... or .md:line refs
    s = re.sub(r"\[[^\]]*(?:unknown:[^\]]*|\.md:\d+[^\]]*)\]", "", s)
    # Remove lingering '.md:<digits>' patterns
    s = re.sub(r"\.md:\d+\]?", "", s)
    # Deduplicate repeated '**Answer**' outside of the beginning
    s = re.sub(r"(?!^)\*\*Answer\*\*", "", s)
    # Collapse multiple consecutive '**Answer**' at the beginning to a single
    s = re.sub(r"^(?:\*\*Answer\*\*\s*){1,}", "**Answer**\n\n", s)
    # Normalize excessive spaces and newlines
    s = re.sub(r"[ \t]{2,}", " ", s)
    # Remove duplicated adjacent lines
    lines = [ln.rstrip() for ln in s.splitlines()]
    deduped = []
    for ln in lines:
        if ln == "":
            # keep at most one blank line
            if deduped and deduped[-1] == "":
                continue
            deduped.append(ln)
            continue
        if deduped and ln == deduped[-1]:
            continue
        deduped.append(ln)
    s = "\n".join(deduped)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def gemini_generate_stream(prompt: str) -> Iterator[str]:
    """
    Stream generator for Gemini API content using API key authentication and explicit model selection.
    Cleans the aggregated text and yields only newly cleaned deltas.
    """
    stream = client.models.generate_content_stream(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    raw_buffer = ""
    last_clean = ""
    for chunk in stream:
        # Some chunks may be empty or non-text
        chunk_text = getattr(chunk, 'text', None)
        if not chunk_text:
            continue
        raw_buffer += chunk_text
        cleaned = _clean_text(raw_buffer)
        # Compute delta vs last emitted clean text
        if cleaned.startswith(last_clean):
            delta = cleaned[len(last_clean):]
        else:
            # Fallback: find common prefix length
            i = 0
            max_i = min(len(cleaned), len(last_clean))
            while i < max_i and cleaned[i] == last_clean[i]:
                i += 1
            delta = cleaned[i:]
        if delta:
            yield delta
            last_clean = cleaned
