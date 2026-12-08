import os
import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel

from prompts import ADVOCATE_PROMPTS, CHAIR_PROMPT, EXTRACTOR_PROMPT
from schemas import AdvocateMemo, PanelVerdict, ProposalBrief

load_dotenv()

ROLE_MODELS = {
    "extractor": "gemini-3.5-flash-lite",
    "advocate": "gemini-3.5-flash-lite",
    "chair": "gemini-3.5-flash-lite",
}

# Optional: set GEMINI_FALLBACK_MODEL in .env to a model your key can use.
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL")

RETRYABLE_CODES = {429, 500, 503, 504}


def get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Missing GEMINI_API_KEY in environment or .env file.")
    return genai.Client(api_key=api_key)


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, genai_errors.APIError):
        return exc.code in RETRYABLE_CODES
    # Empty or malformed JSON from the model (pydantic's ValidationError is a ValueError)
    return isinstance(exc, ValueError)


def _generate_json(
    client: genai.Client,
    *,
    model_role: str,
    contents: str,
    system_instruction: str,
    schema: type[BaseModel],
    temperature: float,
    max_attempts: int = 4,
    base_delay: float = 2.0,
    max_delay: float = 20.0,
):
    models = [ROLE_MODELS[model_role]]
    if FALLBACK_MODEL and FALLBACK_MODEL != models[0]:
        models.append(FALLBACK_MODEL)

    last_exc: Exception | None = None
    for model in models:
        for attempt in range(1, max_attempts + 1):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_json_schema=schema.model_json_schema(),
                        temperature=temperature,
                    ),
                )
                if not response.text:
                    raise ValueError("Empty response from model")
                return schema.model_validate_json(response.text)
            except Exception as e:
                last_exc = e
                if not _is_retryable(e):
                    raise
                if attempt < max_attempts:
                    delay = min(max_delay, base_delay * 2 ** (attempt - 1))
                    time.sleep(delay + random.uniform(0, delay * 0.25))
    raise last_exc


def extract_brief(client: genai.Client, raw_proposal: str, domain: str) -> ProposalBrief:
    return _generate_json(
        client,
        model_role="extractor",
        contents=f"Domain: {domain}\n\nRaw Proposal:\n{raw_proposal}",
        system_instruction=EXTRACTOR_PROMPT,
        schema=ProposalBrief,
        temperature=0.2,
    )


def run_single_advocate(
    client: genai.Client, role: str, brief: ProposalBrief, strictness: str
) -> AdvocateMemo:
    prompt = (
        f"Assigned Role: {role}\n"
        f"Strictness Level: {strictness}\n\n"
        f"Structured Proposal Brief:\n{brief.model_dump_json(indent=2)}"
    )
    return _generate_json(
        client,
        model_role="advocate",
        contents=prompt,
        system_instruction=ADVOCATE_PROMPTS[role],
        schema=AdvocateMemo,
        temperature=0.4,
    )


def synthesize_verdict(
    client: genai.Client, brief: ProposalBrief, memos: list[AdvocateMemo]
) -> PanelVerdict:
    serialized_memos = "\n\n".join(m.model_dump_json(indent=2) for m in memos)
    prompt = (
        f"Proposal Brief:\n{brief.model_dump_json(indent=2)}\n\n"
        f"Advocate Memos:\n{serialized_memos}"
    )
    return _generate_json(
        client,
        model_role="chair",
        contents=prompt,
        system_instruction=CHAIR_PROMPT,
        schema=PanelVerdict,
        temperature=0.2,
    )


def run_panel(
    raw_proposal: str,
    domain: str = "Software / AI Product",
    selected_roles: list[str] | None = None,
    strictness: str = "Tough",
) -> dict:
    client = get_client()
    roles = selected_roles or list(ADVOCATE_PROMPTS.keys())

    brief = extract_brief(client, raw_proposal, domain)

    memos_by_role: dict[str, AdvocateMemo] = {}
    failed_roles: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {
            executor.submit(run_single_advocate, client, role, brief, strictness): role
            for role in roles
        }
        for future in as_completed(futures):
            role = futures[future]
            try:
                memos_by_role[role] = future.result()
            except Exception as e:
                failed_roles[role] = str(e)

    if not memos_by_role:
        raise RuntimeError(f"All advocates failed: {failed_roles}")

    ordered_memos = [memos_by_role[r] for r in roles if r in memos_by_role]
    verdict = synthesize_verdict(client, brief, ordered_memos)

    return {
        "brief": brief,
        "memos": ordered_memos,
        "verdict": verdict,
        "failed_roles": failed_roles,
    }