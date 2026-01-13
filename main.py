import json
import os
import re
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import requests

# =========================
# Debug
# =========================

DEBUG = True

# =========================
# Config
# =========================

NDE_GRAPHQL_ENDPOINT = os.getenv(
    "NDE_GRAPHQL_ENDPOINT",
    "https://termennetwerk-api.netwerkdigitaalerfgoed.nl/graphql",
)

SOURCE_URIS = [
    "https://data.cultureelerfgoed.nl/term/id/cht",  # CHT (NL)
]

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma:2b")

MAX_RESULTS_TO_SHOW = 5

BROADER_HINTS = [
    "metaal",
    "legering",
    "hout",
    "steen",
    "glas",
    "keramiek",
    "aardewerk",
    "porselein",
    "textiel",
    "leer",
    "papier",
    "verf",
    "gips",
    "beton",
    "kunststof",
]

# =========================
# GraphQL helpers
# =========================

def build_search_query(source_uris: List[str], term: str) -> str:
    sources = ", ".join(f'"{s}"' for s in source_uris)
    return f"""
    query {{
      terms(
        sources: [{sources}],
        query: "{term}"
      ) {{
        source {{
          uri
          name
        }}
        result {{
          __typename
          ... on Terms {{
            terms {{
              uri
              prefLabel
              broader {{
                uri
                prefLabel
              }}
            }}
          }}
          ... on Error {{
            message
          }}
        }}
      }}
    }}
    """

def nde_graphql(query: str) -> Dict[str, Any]:
    if DEBUG:
        print("\n[DEBUG] GraphQL query:")
        print(query.strip())

    start = time.perf_counter()

    resp = requests.post(
        NDE_GRAPHQL_ENDPOINT,
        headers={"Content-Type": "application/json"},
        json={"query": query},
        timeout=20,
    )

    duration = time.perf_counter() - start
    if DEBUG:
        print(f"[DEBUG] GraphQL response in {duration:.2f} sec")

    resp.raise_for_status()
    return resp.json()

def nde_search_terms(term: str) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    query = build_search_query(SOURCE_URIS, term)
    data = nde_graphql(query)

    per_source = data.get("data", {}).get("terms", [])
    if not per_source:
        return [], "Geen response van API."

    entry = per_source[0]
    result = entry.get("result", {})

    if result.get("__typename") == "Error":
        return [], result.get("message", "Onbekende fout.")

    if result.get("__typename") != "Terms":
        return [], f"Onverwacht result type: {result.get('__typename')}"

    return result.get("terms", []) or [], None

# =========================
# Print helpers
# =========================

def print_terms(title: str, terms: List[Dict[str, Any]]) -> None:
    print(f"\n{title}")
    if not terms:
        print("  (geen termen)")
        return
    for i, t in enumerate(terms[:MAX_RESULTS_TO_SHOW], start=1):
        print(f"  {i}. {t.get('prefLabel')} ({t.get('uri')})")

def print_broader(terms: List[Dict[str, Any]]) -> None:
    if not terms:
        return
    broader = terms[0].get("broader") or []
    if not broader:
        print("  Broader: (geen)")
        return
    print("  Broader (1 niveau):")
    for b in broader:
        print(f"   - {b.get('prefLabel')} ({b.get('uri')})")

# =========================
# Broader heuristiek
# =========================

def normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())

def derive_broader_candidates(term: str) -> List[Tuple[str, str]]:
    t = normalize(term)
    candidates: List[Tuple[str, str]] = []

    tokens = re.split(r"[\s\-_\/]+", t)
    tokens = [tok for tok in tokens if tok]

    if len(tokens) > 1:
        candidates.append((tokens[-1], "laatste deel van samenstelling"))

    for hint in BROADER_HINTS:
        if hint in t and hint != t:
            candidates.append((hint, "materiaal-hint"))

    seen = set()
    out: List[Tuple[str, str]] = []
    for c, reason in candidates:
        if c not in seen:
            seen.add(c)
            out.append((c, reason))
    return out

# =========================
# LLM via Ollama
# =========================

def generate_5_suggestions_offline(term: str) -> Optional[List[str]]:
    prompt = f"""
Je helpt bij terminologie in Nederlandse erfgoedthesauri
(zoals CHT of ART).

BELANGRIJK:
- Denk niet creatief.
- Gebruik alleen nuchtere, bestaande erfgoed- of materiaalbegrippen.
- Vermijd metaforen, abstracte of biologische termen.
- Vermijd woorden als: organisch, kunstmatig, symbolisch, abstract.

Ingevoerde term:
"{term}"

Context:
De term is een vakterm voor een MATERIAAL
(dat gebruikt wordt bij historische objecten).

Taak:
Noem precies 5 mogelijke BOVENLIGGENDE MATERIAALCONCEPTEN
die logisch zijn voor deze term.

Regels:
- Alleen Nederlandse zelfstandige naamwoorden.
- Maximaal 2 woorden per suggestie.
- Geen uitleg.
- Geen opsommingen met nummers.

Output:
ALLEEN geldig JSON in exact dit formaat:
{{"suggestions":["term1","term2","term3","term4","term5"]}}
""".strip()

    if DEBUG:
        print("\n[DEBUG] Ollama prompt:")
        print(prompt)

    try:
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.3},
            },
            timeout=60,
        )
        resp.raise_for_status()
    except Exception as e:
        print(f"\n[LLM] Fout bij Ollama: {e}")
        return None

    text = resp.json().get("response", "").strip()

    if DEBUG:
        print("\n[DEBUG] Ollama raw output:")
        print(text)

    # 1️⃣ Probeer strikt JSON
    try:
        obj = json.loads(text)
        suggestions = obj.get("suggestions")
        if isinstance(suggestions, list) and len(suggestions) == 5:
            return [s.strip() for s in suggestions if s.strip()]
    except json.JSONDecodeError:
        pass

    # 2️⃣ Fallback: genummerde lijst
    lines = []
    for line in text.splitlines():
        m = re.match(r"\s*\d+\.\s*(.+)", line)
        if m:
            lines.append(m.group(1).strip())

    if len(lines) >= 5:
        return lines[:5]

    print("\n[LLM] Kon output niet parsen.")
    return None

# =========================
# CLI
# =========================

def ask_yes_no(prompt: str) -> bool:
    while True:
        ans = input(prompt).strip().lower()
        if ans in ("j", "ja", "y", "yes"):
            return True
        if ans in ("n", "nee", "no"):
            return False
        print("Typ 'j' of 'n'.")

def main() -> None:
    print("=== NDE Termennetwerk PoC (CHT + Ollama) ===")
    print(f"NDE endpoint: {NDE_GRAPHQL_ENDPOINT}")
    print("Bronnen:")
    for s in SOURCE_URIS:
        print(f" - {s}")
    print()

    term = input("Voer een term in: ").strip()
    if not term:
        print("Geen term ingevoerd. Stop.")
        sys.exit(0)

    print(f"\n[1] Zoeken naar: '{term}'")
    terms, _ = nde_search_terms(term)
    if terms:
        print_terms("[Resultaten] Exacte zoekopdracht", terms)
        print_broader(terms)
        sys.exit(0)

    print("  -> 0 resultaten.")

    candidates = derive_broader_candidates(term)
    found_terms = None

    for cand, reason in candidates:
        print(f"\n[2] Probeer bredere zoekterm: '{cand}' ({reason})")
        t2, _ = nde_search_terms(cand)
        if t2:
            found_terms = t2
            print_terms("[Resultaten] Broader-zoekopdracht", t2)
            print_broader(t2)
            break
        print("  -> 0 resultaten.")

    print("\n[3] Reflectie met LLM (optioneel)")
    if ask_yes_no("Wil je de LLM vragen om een beter conceptueel tussenniveau? (j/n): "):
        suggestions = generate_5_suggestions_offline(term)
        if suggestions:
            print("\n[LLM] Conceptuele suggesties:")
            for i, s in enumerate(suggestions, start=1):
                print(f"  {i}. {s}")

    print("\nKlaar.")

if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as e:
        print(f"\nHTTP fout: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nAfgebroken.")
        sys.exit(0)
