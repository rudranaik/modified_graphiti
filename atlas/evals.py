# evals_debug.py
from __future__ import annotations
import os, asyncio, time, textwrap
from datetime import datetime
from typing import Optional, List, Tuple, Any
import dotenv

dotenv.load_dotenv()

from graphiti_core import Graphiti
from graphiti_core.driver.neo4j_driver import Neo4jDriver
try:
    from graphiti_core.search.search_config_recipes import (
        COMBINED_HYBRID_SEARCH_RRF,
        EDGE_HYBRID_SEARCH_RRF,
    )
except Exception as e:
    print("⚠️ Could not import recipes:", e)
    COMBINED_HYBRID_SEARCH_RRF = EDGE_HYBRID_SEARCH_RRF = None

import openai
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
assert OPENAI_API_KEY, "Set OPENAI_API_KEY in your environment."
assert GROQ_API_KEY, "Set GROQ_API_KEY in your environment."
client = openai.OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

NEO4J_URI   = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
NEO4J_USER  = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASS  = os.getenv("NEO4J_PASS", "password1")

DATABASES = [
    ("career_schema", "neo4j"),
    ("career_schema2", "neo4j-neo"),
]
RETRIEVALS = [
    ("search", None),
    ("_search", "COMBINED_HYBRID_SEARCH_RRF"),
    ("_search", "EDGE_HYBRID_SEARCH_RRF"),
]
QUERIES = [
    ("impact_metrics", "How much impact (quantifiable) did Rudra generate in the companies he worked for?"),
    ("timeline", "Lay out Rudra’s career milestones in chronological order with dates and durations."),
]

LIMIT = 20
COLW = 60


def fmt_date(dt):
    if not dt:
        return "—"
    if isinstance(dt, datetime):
        return dt.strftime("%b %Y")
    return str(dt)


def wrap_block(s, width=COLW):
    return "\n".join(textwrap.fill(line, width=width) for line in s.splitlines() or [""])


async def run_one(database: str, retriever: str, recipe_name: Optional[str], query_text: str):
    print(f"\n=== Running {database} | {retriever} | {recipe_name or '-'} === | {query_text} === ")

    driver = Neo4jDriver(uri=NEO4J_URI, user=NEO4J_USER, password=NEO4J_PASS, database=database)
    g = Graphiti(graph_driver=driver)

    # Build config
    if retriever == "_search":
        print("Building search config…")
        cfg = None
        if recipe_name == "COMBINED_HYBRID_SEARCH_RRF": cfg = COMBINED_HYBRID_SEARCH_RRF
        elif recipe_name == "EDGE_HYBRID_SEARCH_RRF": cfg = EDGE_HYBRID_SEARCH_RRF
        if cfg: cfg.limit = LIMIT
    else:
        cfg = None

    # ---- Retrieval
    print("→ Starting retrieval…")
    t0 = time.monotonic()
    try:
        if retriever == "_search":
            results = await g._search(query=query_text, config=cfg)
        else:
            try:
                results = await g.search(query=query_text, limit=LIMIT)
            except TypeError:
                results = await g.search(query=query_text)
    except Exception as e:
        print("❌ Retrieval failed:", e)
        await g.close()
        return
    retrieval_ms = int((time.monotonic() - t0) * 1000)
    print(f"✅ Retrieval complete in {retrieval_ms} ms")
    # print("Type of results:", type(results))

    # ---- Inspect shape
    if isinstance(results, list):
        print(f"List length: {len(results)}")
        # if len(results) > 0:
        #     print("First item type:", type(results[0]))
        #     print("First item attrs:", dir(results[0]))
    elif hasattr(results, "__dict__"):
        # print("Results dict keys:", list(vars(results).keys())[:10])
        pass

    # ---- Normalize
    edges = getattr(results, "edges", None)
    nodes = getattr(results, "nodes", None)
    if isinstance(results, list):
        print("→ Treating results as list; guessing edges/nodes heuristically")
        edges, nodes = [], []
        for item in results:
            if hasattr(item, "fact"):
                edges.append(item)
            elif hasattr(item, "name"):
                nodes.append(item)
        print(f"Guessed {len(edges)} edges, {len(nodes)} nodes")

    # ---- Context building
    print("→ Building context for LLM…")
    facts_lines = []
    for e in edges[:10]:  # show a few more facts
        vf, vt = fmt_date(getattr(e, "valid_at", None)), fmt_date(getattr(e, "invalid_at", None))
        fact = getattr(e, "fact", None) or str(e)
        facts_lines.append(f"- {fact}  (Valid: {vf} → {vt})")

    entity_lines = []
    if nodes:
        entity_lines.append("\nRelevant Entities:")
        added = 0
        for n in nodes:
            name = getattr(n, "name", None)
            summary = getattr(n, "summary", None)
            if name and summary:
                entity_lines.append(f"- {name}: {summary}")
                added += 1
            elif name:
                entity_lines.append(f"- {name}")
                added += 1
            elif summary:
                entity_lines.append(f"- {summary}")
                added += 1
            if added >= 8:  # cap entity lines so the prompt doesn't blow up
                break
        print(f"Included {added} entity summaries in context.")
    else:
        print("No nodes/entities available to include in context.")

    context = "\n".join(facts_lines + entity_lines)

    prompt = f"""You are given facts and entities from a temporal graph.

    Facts & Entities:
    {context}

    Answer the user question concisely and concretely. Be specific with metrics and dates when present.
    User question: {query_text}
    """

    # ---- LLM call
    print("→ Sending to LLM…")
    t1 = time.monotonic()
    try:
        resp = client.responses.create(model="openai/gpt-oss-120b", input=prompt)
        llm_ms = int((time.monotonic() - t1) * 1000)
        print(f"✅ LLM responded in {llm_ms} ms")
        print("\nLLM Output:\n", resp.output_text[:800], "\n---\n")
    except Exception as e:
        print("❌ LLM error:", e)

    await g.close()
    print(f"=== Finished {database} | {retriever} | {recipe_name or '-'} === | {query_text} === \n")


async def main():
    for query_id, query_text in QUERIES:
        print(f"\n==================== QUERY: {query_id.upper()} ====================")
        for schema_name, db in DATABASES:
            for retriever, recipe in RETRIEVALS:
                await run_one(database=db, retriever=retriever, recipe_name=recipe, query_text=query_text)


if __name__ == "__main__":
    asyncio.run(main())
