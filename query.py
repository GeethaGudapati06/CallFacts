import sys
import json
from pathlib import Path


FACTS_FILE = Path("facts.json")


def load_facts():
    if not FACTS_FILE.exists():
        print("facts.json not found. Run extract.py first.")
        sys.exit(1)
    return json.loads(FACTS_FILE.read_text(encoding="utf-8"))


def matches_product(fact, product_query):
    product_query = product_query.lower()
    a = (fact.get("product_a") or "").lower()
    b = (fact.get("product_b") or "").lower()
    return product_query in a or product_query in b


def parse_question(question):
    question = question.lower().strip().rstrip("?")

    if "substitut" in question:
        relationship_filter = "substitution"
    elif "incompatible" in question:
        relationship_filter = "incompatibility"
    elif "compatible" in question:
        relationship_filter = "compatibility"
    elif "works with" in question:
        relationship_filter = "works_with"
    else:
        relationship_filter = None

    for keyword in ["with", "for"]:
        if keyword in question:
            product_name = question.split(keyword)[-1].strip()
            return relationship_filter, product_name

    return relationship_filter, question.strip()


def print_fact(fact):
    print(f"  Type     : {fact.get('relationship_type')}")
    print(f"  Product A: {fact.get('product_a')}")
    print(f"  Product B: {fact.get('product_b')}")
    print(f"  Snippet  : {fact.get('source_snippet')}")
    print(f"  Source   : {fact.get('transcript_id')}")
    print()


def main():
    if len(sys.argv) < 2:
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    relationship_filter, product_name = parse_question(question)

    if not product_name:
        print("Could not understand the product name. Please try again.")
        sys.exit(1)

    facts = load_facts()

    results = [
        f for f in facts
        if matches_product(f, product_name)
        and (relationship_filter is None
             or f.get("relationship_type") == relationship_filter)
    ]

    if not results:
        print("  No matching facts found.")
        return

    for fact in results:
        print_fact(fact)

if __name__ == "__main__":
    main()