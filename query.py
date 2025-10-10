import asyncio
from graphiti_core import Graphiti
# from graphiti_core.search import search_config
from graphiti_core.search.search_config import SearchConfig
from graphiti_core.search.search_config_recipes import NODE_HYBRID_SEARCH_RRF
from graphiti_core.search.search_config_recipes import COMBINED_HYBRID_SEARCH_RRF, EDGE_HYBRID_SEARCH_RRF
from graphiti_core.driver.neo4j_driver import Neo4jDriver

import json
from pprint import pprint
import openai
import os
import dotenv
dotenv.load_dotenv()

NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "password1"
DATABASE_NAME = "neo4j-neo"

sc = EDGE_HYBRID_SEARCH_RRF.model_copy(deep=True)
sc.limit = 50

async def main():
    driver1 = Neo4jDriver(
        uri=NEO4J_URI,
        user=NEO4J_USER,
        password=NEO4J_PASS,
        database=DATABASE_NAME  # Your custom database name
    )
    graphiti = Graphiti(graph_driver=driver1)
    q = "How much sales did Rudra generate in the companies he worked for?"
    results = await graphiti._search(
        query=q,
        config=sc
    )
    lresults = ""
    extracted_facts = [
        {
            'fact': edge.fact,
            'valid_at': edge.valid_at,
            'invalid_at': edge.invalid_at
        }
        for edge in results.edges
    ]
    for e in extracted_facts:
        # print(e),
        # lresults += f"Fact: {r.fact} valid from {r.valid_at.date() if r.valid_at else 'N/A'} valid till {r.invalid_at.date() if r.invalid_at else 'N/A'} Relationship type : {r.name}\n\n"
        lresults += f"Fact: {e['fact']} valid from {e['valid_at'].date() if e['valid_at'] else 'N/A'} valid till {e['invalid_at'].date() if e['invalid_at'] else 'N/A'}\n\n"
        print("\n")
        print("-" * 100)
    print("+" * 100)
    print("+" * 100)
    print(lresults)
    await graphiti.close()

    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.responses.create(
        model="gpt-5",
        input=lresults + "\n\n" + "Given the above results retrieved from a Graphiti graph, answer the question: " + q
    )
    print(response.output_text)

if __name__ == "__main__":
    asyncio.run(main())
