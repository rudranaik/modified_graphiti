import asyncio
import os
import dotenv
dotenv.load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

from graphiti_core import Graphiti
# from graphiti_core.search import search_config
from graphiti_core.search.search_config import SearchConfig
from graphiti_core.search.search_config_recipes import NODE_HYBRID_SEARCH_RRF
from graphiti_core.search.search_config_recipes import COMBINED_HYBRID_SEARCH_RRF, EDGE_HYBRID_SEARCH_RRF
from graphiti_core.driver.neo4j_driver import Neo4jDriver

import json
from pprint import pprint
import openai

NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "password1"
DATABASE_NAME = "oss"



async def main():
    driver1 = Neo4jDriver(
        uri=NEO4J_URI,
        user=NEO4J_USER,
        password=NEO4J_PASS,
        database=DATABASE_NAME  
    )
    graphiti = Graphiti(graph_driver=driver1)
    q = "what did Gifta do??"
    results = await graphiti.search(query=q,num_results=50, group_id="gifta")
    for i,r in enumerate(results):
        print(f"Fact number:{i} : {r.fact} \n\n {r} \n\n\n")
    print("-" * 100)
    print("\n\n\n")

if __name__ == "__main__":
    asyncio.run(main())
