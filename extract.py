import os
import re
import json
import time
import logging
from pathlib import Path
from google import genai
from google.genai import types

log = logging.getLogger(__name__)

TRANSCRIPTS_DIR = Path("transcripts")
OUTPUT_FILE     = Path("facts.json")
MODEL_NAME      = "gemini-2.0-flash"

# Instructions to Gemini

SYSTEM_PROMPT = """
You are a fact-extraction assistant for a B2B parts
distribution company (HVAC, plumbing, electrical parts).

You will be given a phone call transcript between a
sales rep and a customer.

Find every fact that describes a RELATIONSHIP between
two products or parts. A relationship is one of:

- "substitution"    : product A can replace product B
- "compatibility"   : product A works with product B
- "incompatibility" : product A does NOT work with product B
- "works_with"      : product A is used alongside product B

For each relationship, return an object with these fields:
- "product_a"         : first product mentioned
- "product_b"         : second product mentioned (or null)
- "relationship_type" : one of the four types above
- "source_snippet"    : exact sentence(s) from the transcript

Rules:
- Return [] if there are no relationships in the transcript
- Return multiple objects if there are multiple relationships
- Copy product names exactly as they appear in the transcript
- Return ONLY a JSON array, no extra text
"""

# Connecting to Gemini

def get_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        log.error("GEMINI_API_KEY not found in environment variables")
        exit()
    return genai.Client(api_key=api_key)


# Cleaning Gemini'S Response

def clean_response(text):
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text).strip()
    text = re.sub(r"```$",        "", text).strip()
    return text


# Sending transcript to Gemini

def extract_facts(client, transcript_text):
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=transcript_text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0,
        ),
    )

    cleaned = clean_response(response.text or "[]")

    try:
        facts = json.loads(cleaned)
        if not isinstance(facts, list):
            log.warning("Unexpected response from Gemini, skipping")
            return []
        return facts
    except json.JSONDecodeError:
        log.error("Could not parse Gemini response: %s", cleaned[:200])
        return []

def main():
    client = get_client()

    transcript_files = sorted(TRANSCRIPTS_DIR.glob("*.txt"))
    if not transcript_files:
        log.warning("No .txt files found in transcripts/ folder")
        return

    all_facts = []

    for file_path in transcript_files:
        log.info("Processing %s", file_path.name)

        transcript_text = file_path.read_text(encoding="utf-8")
        facts = extract_facts(client, transcript_text)

        for fact in facts:
            fact["transcript_id"] = file_path.name
            all_facts.append(fact)

        time.sleep(1)

    OUTPUT_FILE.write_text(json.dumps(all_facts, indent=2), encoding="utf-8")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()