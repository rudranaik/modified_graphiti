from __future__ import annotations
import asyncio
from datetime import datetime, timezone
from graphiti_core import Graphiti
from graphiti_core.nodes import EpisodeType
import pypdfium2 as pdfium
from pydantic import BaseModel, Field, AnyUrl
from typing import Optional, List, Literal
from datetime import date
from simple_schema import entity_types, edge_types, edge_type_map
from graphiti_core.llm_client import LLMConfig, OpenAIClient
from graphiti_core.driver.neo4j_driver import Neo4jDriver
import os
import dotenv
from preclean_local import run_llm, convert_pdf_to_text
dotenv.load_dotenv()

llm_config = LLMConfig(
    model="gpt-5-mini",
    api_key=os.getenv("OPENAI_API_KEY")
)
llm_client = OpenAIClient(config=llm_config)
# from career_schema2 import entity_types, edge_types, edge_type_map

NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "password1"
PDF_PATH = "/Users/rudranaik/Desktop/Resume Drafts/Post Swym/Rudra Naik CV.pdf"
DATABASE_NAME = "oss"
FILE = "rudra.txt"
FILE1 = "gifta.txt"
FILE2 = "Gifta_x_Vodafone_1.txt"
FILE3 = "Gifta_Vodafone_2.txt"
FILE4 = "Gifta Vodafone technical interview 3.txt"
async def main():
    driver1 = Neo4jDriver(
        uri=NEO4J_URI,
        user=NEO4J_USER,
        password=NEO4J_PASS,
        database=DATABASE_NAME  # Your custom database name
    )
    g = Graphiti(graph_driver=driver1)
    # run once per database
    await g.build_indices_and_constraints()

    # with open(FILE, "r", encoding="utf-8") as file:
    #     text = file.read()
    # text = run_llm(convert_pdf_to_text(PDF_PATH))

    for F in [FILE, FILE1, FILE2, FILE3, FILE4]:
        with open(F, "r", encoding="utf-8") as file:
            text = file.read()
        await g.add_episode(
            name="resume" if F == FILE or F == FILE1 else "interview",
            episode_body=text,
            source=EpisodeType.text,
            entity_types=entity_types,
            edge_types=edge_types,
            edge_type_map=edge_type_map,
            source_description="resume" if text == FILE or FILE1 else "interview",
            reference_time=datetime.now(timezone.utc),
            group_id="rudra" if text == FILE else "gifta"
        )
    # await g.add_episode(
    #         name="resume" if F == FILE or F == FILE1 else "interview",
    #         episode_body=text,
    #         source=EpisodeType.text,
    #         entity_types=entity_types,
    #         edge_types=edge_types,
    #         edge_type_map=edge_type_map,
    #         source_description="resume" if text == FILE or FILE1 else "interview",
    #         reference_time=datetime.now(timezone.utc),
    #         group_id="rudra" if text == FILE else "gifta")
    await g.close()

if __name__ == "__main__":
    asyncio.run(main())
