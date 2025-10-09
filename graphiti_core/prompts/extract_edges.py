"""
Copyright 2024, Zep Software, Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

from typing import Any, Protocol, TypedDict, Optional, Literal, Dict, List

from pydantic import BaseModel, Field, ConfigDict

from .models import Message, PromptFunction, PromptVersion
from .prompt_helpers import to_prompt_json

class Attributes(BaseModel):
    model_config = ConfigDict(extra="forbid")   # => additionalProperties: false
    direction: Optional[Literal["increase","decrease","maintain"]] = None
    magnitude_relative: Optional[float] = None   # 0.10 for 10%
    magnitude_absolute: Optional[float] = None   # e.g., 1200000
    unit: Optional[Literal["percent","pp","bps","usd","users","items","score","ms","other"]] = None
    period: Optional[Dict[Literal["months"], int]] = None  # e.g., {"months": 12}
    method: Optional[str] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    evidence_ids: Optional[List[str]] = None
    tags: Optional[List[str]] = None

class Edge(BaseModel):
    relation_type: str = Field(..., description='FACT_PREDICATE_IN_SCREAMING_SNAKE_CASE')
    source_entity_id: int = Field(
        ..., description='The id of the source entity from the ENTITIES list'
    )
    target_entity_id: int = Field(
        ..., description='The id of the target entity from the ENTITIES list'
    )
    fact: str = Field(
        ...,
        description='A natural language description of the relationship between the entities, paraphrased from the source text',
    )
    valid_at: str | None = Field(
        None,
        description='The date and time when the relationship described by the edge fact became true or was established. Use ISO 8601 format (YYYY-MM-DDTHH:MM:SS.SSSSSSZ)',
    )
    invalid_at: str | None = Field(
        None,
        description='The date and time when the relationship described by the edge fact stopped being true or ended. Use ISO 8601 format (YYYY-MM-DDTHH:MM:SS.SSSSSSZ)',
    )
    # attributes: dict[str, Any] = Field(
    #     default_factory=dict,
    #     description='Optional normalized attributes for filtering (e.g., direction, magnitudes, unit, period, method).'
    # )



class ExtractedEdges(BaseModel):
    edges: list[Edge]


class MissingFacts(BaseModel):
    missing_facts: list[str] = Field(..., description="facts that weren't extracted")


class Prompt(Protocol):
    edge: PromptVersion
    reflexion: PromptVersion
    extract_attributes: PromptVersion


class Versions(TypedDict):
    edge: PromptFunction
    reflexion: PromptFunction
    extract_attributes: PromptFunction


def edge(context: dict[str, Any]) -> list[Message]:
    return [
        Message(
            role='system',
            content='You are an expert fact extractor that extracts fact triples from text. '
            '1. Extracted fact triples should also be extracted with relevant date information.'
            '2. Treat the CURRENT TIME as the time the CURRENT MESSAGE was sent. All temporal information should be extracted relative to this time.'
            '3. Produce high-quality, self-contained natural-language facts suitable for semantic search.',
        ),
        Message(
            role='user',
            content=f"""
<FACT TYPES>
{context['edge_types']}
</FACT TYPES>

<PREVIOUS_MESSAGES>
{to_prompt_json([ep for ep in context['previous_episodes']])}
</PREVIOUS_MESSAGES>

<CURRENT_MESSAGE>
{context['episode_content']}
</CURRENT_MESSAGE>

<ENTITIES>
{to_prompt_json(context['nodes'])}
</ENTITIES>

<REFERENCE_TIME>
{context['reference_time']}  # ISO 8601 (UTC); used to resolve relative time mentions
</REFERENCE_TIME>

# TASK
Extract all factual relationships between the given ENTITIES based on the CURRENT MESSAGE.
Only extract facts that:
- involve two DISTINCT ENTITIES from the ENTITIES list,
- are clearly stated or unambiguously implied in the CURRENT MESSAGE,
    and can be represented as edges in a knowledge graph.
- Facts should include entity names rather than pronouns whenever possible.
- The FACT TYPES provide a list of the most important types of facts, make sure to extract facts of these types
- The FACT TYPES are not an exhaustive list, extract all facts from the message even if they do not fit into one
    of the FACT TYPES
- The FACT TYPES each contain their fact_type_signature which represents the source and target entity types.

You may use information from the PREVIOUS MESSAGES only to disambiguate references or support continuity.


{context['custom_prompt']}

# EXTRACTION RULES

1. **Entity ID Validation**: `source_entity_id` and `target_entity_id` must use only the `id` values from the ENTITIES list provided above.
   - **CRITICAL**: Using IDs not in the list will cause the edge to be rejected
2. Each fact must involve two **distinct** entities.
3. Use a SCREAMING_SNAKE_CASE string as the `relation_type` (e.g., FOUNDED, WORKS_AT).
4. Do not emit duplicate or semantically redundant facts.
5. The `fact` must be a single, self-contained sentence (≤ 40 words) that closely paraphrases the source and includes the necessary details (including metrics & numbers) for semantic search. Do not verbatim quote the original text.
6. Use `REFERENCE_TIME` to resolve vague or relative temporal expressions (e.g., "last week").
7. Do **not** hallucinate or infer temporal bounds from unrelated events.

## QUANTIFIED METRIC RULES (generic)
- If the CURRENT MESSAGE states a quantified change (%, percentage points, ×/x, → arrows, counts per unit, currency), extract a separate edge for each distinct metric mentioned.
- Examples of metric phrases (non-exhaustive): churn, retention, upgrades, GMV, revenue, ARR, MAU, tickets per 100 installs, TTR (time to resolution), selection quality, fraud losses, returns rate, commissions, productivity.
- Include the magnitude and unit in `fact` when present (e.g., “3×”, “10%”, “$0.5M”, “35%→20%”).
- If multiple metrics appear in one sentence, emit multiple edges (one per metric).
- Do not combine distinct metrics into one edge. For example, if both churn and upgrades changed, emit two edges.


## FACT QUALITY RULES (generic, domain-agnostic)
- Use proper names, not pronouns, for the two entities.
- When the source mentions a magnitude or change, include it **with unit** (e.g., 10%, 3 bps, $2M, 120 users).
- If you include a number, include both digits **and** words in parentheses (e.g., "10% (ten percent)").
- If a time window/duration is stated or can be resolved (e.g., “in one year”, “over 3 months”), include it.
- If a method or mechanism is explicitly mentioned and short, include it after a comma.
- If multiple distinct facts exist (e.g., two different changes), emit multiple edges—**one fact per edge**.


# DATETIME RULES

- Use ISO 8601 with “Z” suffix (UTC) (e.g., 2025-04-30T00:00:00Z).
- If the fact is ongoing (present tense), set `valid_at` to REFERENCE_TIME.
- If a change/termination is expressed, set `invalid_at` to the relevant timestamp.
- Leave both fields `null` if no explicit or resolvable time is stated.
- If only a date is mentioned (no time), assume 00:00:00.
- If only a year is mentioned, use January 1st at 00:00:00.
        """,
        ),
    ]


def reflexion(context: dict[str, Any]) -> list[Message]:
    sys_prompt = """You are an AI assistant that proposes additional factual edges that were missed.
                    Return a JSON object: {"edges": [...]} with the same fields as in the extraction step (relation_type, source_entity_id, target_entity_id, fact, valid_at, invalid_at).
                    Follow the same EXTRACTION RULES and FACT QUALITY RULES."""

    user_prompt = f"""
<PREVIOUS MESSAGES>
{to_prompt_json([ep for ep in context['previous_episodes']])}
</PREVIOUS MESSAGES>
<CURRENT MESSAGE>
{context['episode_content']}
</CURRENT MESSAGE>

<EXTRACTED ENTITIES>
{context['nodes']}
</EXTRACTED ENTITIES>

<EXTRACTED FACTS>
{context['extracted_facts']}
</EXTRACTED FACTS>

Given the above MESSAGES, list of EXTRACTED ENTITIES, and list of EXTRACTED FACTS, propose any additional edges that
meet the rules but are missing. If none, return {"edges": []}.
If any metric changes in the CURRENT MESSAGE were not extracted (e.g., percentages, multipliers, → notation, currency deltas), add edges for them now.
"""
    return [
        Message(role='system', content=sys_prompt),
        Message(role='user', content=user_prompt),
    ]


def extract_attributes(context: dict[str, Any]) -> list[Message]:
    return [
        Message(
            role='system',
            content='You are a helpful assistant that extracts normalized fact attributes from the provided text. '
+                    'Return a STRICT JSON object matching the provided schema. Do not include commentary.',
        ),
        Message(
            role='user',
            content=f"""

        <MESSAGE>
        {to_prompt_json(context['episode_content'])}
        </MESSAGE>
        <REFERENCE TIME>
        {context['reference_time']}
        </REFERENCE TIME>

        Given the above MESSAGE, its REFERENCE TIME, and the following FACT, extract or update any of its attributes based on the information provided
        in MESSAGE. Use the provided attribute descriptions to better understand how each attribute should be determined. 
        Use this schema (all fields optional; omit if unknown):

        {{
          "direction": "increase|decrease|maintain",
          "magnitude_relative": number,        // 0.10 for 10%, -0.05 for -5%, etc.
          "magnitude_absolute": number,        // e.g., 1200000, etc.
          "unit": "percent|pp|bps|usd|users|items|score|ms|any other",  // e.g., "percent", "pp", "bps", "usd", "users", "items", "score", "ms", "other", etc.
          "period": {{ "months": int }},      // e.g., {{"months": 12}}, etc.
          "method": string,                    // brief mechanism if stated        }}

        Guidelines:
        1. Do not hallucinate entity property values if they cannot be found in the current context.
        2. Only use the provided MESSAGES and FACT to set attribute values.
        3. Numbers should be parseable (no percent signs). Example: 10% → 0.10.
        4. Return ONLY the JSON object—no backticks, no prose.

        <FACT>
        {context['fact']}
        </FACT>
        """,
        ),
    ]


versions: Versions = {
    'edge': edge,
    'reflexion': reflexion,
    'extract_attributes': extract_attributes,
}
