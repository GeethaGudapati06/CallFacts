# callfacts

A pipeline that reads B2B sales call transcripts, extracts structured product relationship facts using Google Gemini, and querying them from the command line.

## Approach

Each transcript is sent to Gemini with instructions to find product relationships and return them as structured JSON. Facts are stored in `facts.json` and queried using natural language questions like "What can substitute for 007?"

## Design Decisions and Tradeoffs

- **JSON over SQLite** — simple and sufficient for 20 transcripts,but would not scale to thousands  of facts.
- **temperature=0** — keeps Gemini responses factual and consistent
- **Substring matching** — simple to implement but misses semantic meaning, so "Taco pump" won't find "007"
- **Natural language queries** — relationship type detected from keywords in the question

## What I'd Improve With More Time

- Replace JSON with a graph database to store product relationships as nodes and edges for more powerful traversal queries
- Add vector embeddings for semantic search so "what replaces the Taco pump" finds the same facts as "substitute for 007"

## Queries
**1. What can substitute for 007?**

Type     : substitution
Product A: Grundfos UPS15-58FC
Product B: 007
Snippet  : We've got the Grundfos UPS15-58FC in stock, that's a
direct drop-in for the 007, same flange pattern, same
flow curve basically.
Source   : transcript_01.txt

**2. What is incompatible with Square D?**

Type     : incompatibility
Product A: Square D Homeline breaker
Product B: Square D QO breaker
Snippet  : But if it's strictly a QO panel, you really shouldn't
substitute, the breaker types aren't interchangeable on
that line, it's a safety and UL listing issue.
Source   : transcript_08.txt

**3. What is compatible with Rheem tanks?**

Type     : compatibility
Product A: Camco 4500W 240V screw-in element
Product B: Rheem tanks
Snippet  : We've got the Camco 4500W 240V screw-in element, works
fine in Rheem tanks.
Source   : transcript_09.txt

**4. What works with GFCI?**

Type     : works_with
Product A: GFCI outlet
Product B: standard outlets
Snippet  : a single GFCI outlet wired correctly can protect any
standard outlets downstream of it on the same branch circuit.
Source   : transcript_19.txt

**5. What can substitute for Powers Process Controls?**

Type     : substitution
Product A: Watts USG-B
Product B: Powers Process Controls
Snippet  : The Watts USG-B is functionally equivalent and meets
ASSE 1017.
Source   : transcript_16.txt