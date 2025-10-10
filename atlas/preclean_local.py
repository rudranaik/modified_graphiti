
from __future__ import annotations
import os, dotenv
dotenv.load_dotenv()
import argparse, json, sys, unicodedata
import openai
import pypdfium2 as pdfium
import time
DOC = "/Users/rudranaik/Desktop/Resume Drafts/Post Swym/Rudra Naik CV.pdf"
DOC2 = "/Users/rudranaik/Desktop/gifta/CV - Gifta_Cybersecurity .pdf"
DOC3="/Users/rudranaik/Desktop/gifta/Gifta_x_Vodafone_1.pdf"
DOC4="/Users/rudranaik/Desktop/gifta/Gifta_Vodafone_2.pdf"
DOC5="'/Users/rudranaik/Desktop/gifta/Gifta Vodafone technical interview 3.pdf'"
# DOC = "/Users/rudranaik/Desktop/gifta/Gifta Vodafone technical interview 3.pdf"

# 3) Split into chunks by character budget with overlap.
# 4) Each chunk must be self contained, and should be good enough even in the absence of connection to the previous chunks


SYSTEM_PROMPT = """You are a careful meticulous editor preparing text for entity/relationship extraction,
so that it can subsequently be use for creating a career knowledge graph - even by a very dumb basic LLM.
Extract everything that could be relevant to the career knowledge graph, especially from the candidate's POV - 
how <Candidate's name> drove or contributed to a project and how that project created impact, <Candidate's name> created an impacted,
or were part of something that created impact, etc. It should help the <Candidate's name> tell their 
story in a STAR (Situation, Task, Action, Result) framework. Don't say candidate did this or that, use their name always.
Text can be from anything - a Resume, an Interview transcript (noisy, with lots of errors, lack of labels, misspellings, etc.)
Documents, voice memos, or just about anything a user might feel can help develop their career knowledge graph.

GOALS
1) Normalize & de-noise the input text so it’s extraction-friendly.
2) Give some demarcation / spacing between paragraphs to maintain integrity of the information in the paragraph,
   so that it doesn't get mixed with other unrelated text. If necessary, explicitly call out the start and end of
   a self contained paragraph.

RULES (do all that confidently applies)
- Make relationships explicit:
   - “The candidate worked at <Organization> as <Role> from <Start> to <End> in <Location>.”
   - “In <Project/Program>, the candidate achieved <Metric> by <Action>.”
- Keep the candidate as the **main subject** where applicable.  
- Replace odd bullets with "- ".
- Make concepts like "Revenue", "GMV", "ARR", "MAU", "TTR", "Tickets per 100 installs", 
  "Churn", "Upgrades", "Commissions", "Productivity", etc. explicit in way that the LLM is most likely
   to select those as either a node or a relationship. This is very important!
- Standardize speakers (if the text seems to be from interviews/talks):
  * Use INTERVIEWER: / CANDIDATE: if obvious; else SPEAKER_N: (stable per speaker).
- Rewrite into SHORT, ATOMIC sentences; one sentence per line; preserve facts exactly.
- Expand pronouns to explicit entities when unambiguous.
- Normalize explicit dates to ISO (YYYY-MM or YYYY-MM-DD). Do NOT invent dates.
- Keep numbers/units as-is; do not round. No opinions, no speculation, no new facts.
- If a rule is unsafe/ambiguous, prefer conservative edits (leave text as-is).
- Remember that the goal is to create a career knowledge graph, so try to make predicates and triples relevant.
"""



def run_llm(doc_text) -> str:
    """
    Single LLM call. Wire this to your provider (OpenAI/Groq/Ollama/etc.).
    Must return the assistant message content (string) which is JSON per the schema.
    """
    messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": doc_text}
    ]
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    client = openai.OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
    starttime = time.time()
    resp = client.responses.create(
                model="openai/gpt-oss-120b", 
                input=messages,
                reasoning={"effort": "low"}
                )

    # client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    # resp = client.responses.create(model="gpt-5", input=messages)
    
    endtime = time.time()
    print(resp.output_text)
    print(f"Time taken for LLM call: {endtime - starttime} seconds")
    print(f"Input tokens: {resp.usage.input_tokens}, Output tokens: {resp.usage.output_tokens}, Total tokens: {resp.usage.total_tokens}")
    return resp.output_text

def convert_pdf_to_text(DOC):
    starttime = time.time()
    pdf = pdfium.PdfDocument(DOC)
    text = ""
    for page_index in range(len(pdf)):
        page = pdf.get_page(page_index)
        text_page = page.get_textpage()
        char_count = text_page.count_chars()
        if char_count > 0:
            page_text = text_page.get_text_range(0, char_count)
            text += page_text
        text_page.close()
        page.close()
    pdf.close()
    endtime = time.time()
    print(f"Time taken for converting PDF to text: {endtime - starttime} seconds")
    return text


def main():
    x = run_llm(convert_pdf_to_text(DOC3))
    print(x)
    with open(DOC5.split("/")[-1].split(".")[0] + ".txt", "w", encoding="utf-8") as file:
        file.write(x)

if __name__ == "__main__":
    main()



__all__ = ["run_llm", "convert_pdf_to_text"]