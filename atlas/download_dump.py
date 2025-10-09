# export_graph.py
from neo4j import GraphDatabase
import csv
import json
import datetime

URI = "neo4j://127.0.0.1:7687"  # or bolt://
AUTH = ("neo4j", "password1")
DATABASE_NAME = "oss" # or neo4j

# ---- helpers
def strip_node_embeddings(props: dict | None) -> dict:
    if not props:
        return {}
    props = dict(props)
    props.pop("name_embedding", None)
    return props

def strip_rel_embeddings(props: dict | None) -> dict:
    if not props:
        return {}
    props = dict(props)
    props.pop("fact_embedding", None)
    return props

def json_safe(obj):
    """Make Neo4j values JSON-serializable (e.g., DateTime)."""
    try:
        from neo4j.time import DateTime, Date, Time, Duration
        neo_temporals = (DateTime, Date, Time, Duration)
    except Exception:
        neo_temporals = tuple()

    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [json_safe(v) for v in obj]
    if isinstance(obj, (bytes, bytearray)):
        return obj.decode("utf-8", "ignore")
    if isinstance(obj, (datetime.datetime, datetime.date, datetime.time)):
        return obj.isoformat()
    if neo_temporals and isinstance(obj, neo_temporals):
        return str(obj)  # Neo4j temporal -> ISO-like string
    # last resort for odd types
    try:
        json.dumps(obj)
        return obj
    except TypeError:
        return str(obj)

def to_json_cell(obj) -> str:
    return json.dumps(json_safe(obj), ensure_ascii=False, separators=(",", ":"))

def run(tx, query):
    return list(tx.run(query))

# ---- exports
def export_nodes(session, path=f"nodes_{DATABASE_NAME}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"):
    # Use elementId() and avoid referencing possibly-missing properties directly.
    q = """
    MATCH (n)
    RETURN elementId(n) AS node_eid,
           coalesce(n.uuid, elementId(n)) AS uuid,
           labels(n) AS labels,
           properties(n) AS props
    """
    recs = session.execute_read(run, q)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["node_id","uuid","labels","name","type","props"])
        for r in recs:
            props = strip_node_embeddings(r["props"])
            name = props.get("name", "")
            ntype = props.get("type", "")
            w.writerow([
                r["node_eid"],
                r["uuid"],
                ";".join(r["labels"]) if isinstance(r["labels"], list) else r["labels"],
                name,
                ntype,
                to_json_cell(props),
            ])

def export_rels(session, path=f"rels_{DATABASE_NAME}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"):
    q = """
    MATCH (a)-[r]->(b)
    RETURN elementId(r) AS rel_eid,
           type(r) AS rel_type,
           coalesce(a.uuid, elementId(a)) AS src_uuid,
           labels(a) AS src_labels,
           coalesce(b.uuid, elementId(b)) AS dst_uuid,
           labels(b) AS dst_labels,
           properties(r) AS props
    """
    recs = session.execute_read(run, q)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rel_id","rel_type","src_uuid","src_labels","dst_uuid","dst_labels","props"])
        for r in recs:
            props = strip_rel_embeddings(r["props"])
            w.writerow([
                r["rel_eid"],
                r["rel_type"],
                r["src_uuid"],
                ";".join(r["src_labels"]) if isinstance(r["src_labels"], list) else r["src_labels"],
                r["dst_uuid"],
                ";".join(r["dst_labels"]) if isinstance(r["dst_labels"], list) else r["dst_labels"],
                to_json_cell(props),
            ])

if __name__ == "__main__":
    driver = GraphDatabase.driver(URI, auth=AUTH, database=DATABASE_NAME)
    with driver.session() as s:
        export_nodes(s)
        export_rels(s)
    driver.close()
    print("Wrote nodes.csv and rels.csv (no deprecated id(), no embeddings, JSON-safe props).")
