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
    pdf = pdfium.PdfDocument(PDF_PATH)
    pypdfium2_text = ""
    # Extract text from each page
    for page_index in range(len(pdf)):
        page = pdf.get_page(page_index)
        text_page = page.get_textpage()
        
        # Get the total number of characters on the page
        char_count = text_page.count_chars()
        if char_count > 0:
            # Extract all text from the page
            page_text = text_page.get_text_range(0, char_count)
            pypdfium2_text += page_text
        
        text_page.close()
        page.close()

    pdf.close()

    text = pypdfium2_text

    await g.add_episode(
        name="resume",
        episode_body=text,
        source=EpisodeType.text,
        entity_types=entity_types,
        edge_types=edge_types,
        edge_type_map=edge_type_map,
        source_description="resume",
        reference_time=datetime.now(timezone.utc)
    )
    await g.close()

if __name__ == "__main__":
    asyncio.run(main())
