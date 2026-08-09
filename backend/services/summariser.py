import os

from functools import lru_cache

from huggingface_hub import InferenceClient


HUGGINGFACE_API_KEY = os.getenv("HF_KEY")
SUMMARY_MODEL = "google/gemma-2-2b-it"


@lru_cache(maxsize=1)
def get_client():
    return InferenceClient(api_key=HUGGINGFACE_API_KEY)


def summarize_resume(text):
    cleaned_text = (text or "").strip()
    if not cleaned_text:
        return ""

    prompt = (
        "Create a consise 100 words professional summary of this candidate."
        "Use your own words and do not copy the original text verbatim.\n\n"
        f"Candidate info:\n{cleaned_text}"
    )

    response = get_client().chat.completions.create(
        model=SUMMARY_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=100,
        temperature=0.5,
    )

    message = response.choices[0].message.content or ""
    return message.strip()


