from __future__ import annotations
from datetime import date
from typing import Optional, List, Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator

# ============== CORE ENTITIES (unchanged) ==============
class Person(BaseModel):
    full_name: str
    headline: Optional[str] = None
    emails: Optional[List[str]] = None
    phones: Optional[List[str]] = None
    nationality: Optional[str] = None
    birth_date: Optional[date] = None

class Organization(BaseModel):
    org_name: str
    org_kind: Optional[str] = Field(None, description="Company, University, NGO, Gov, etc.")
    industry: Optional[str] = None
    size: Optional[str] = None
    founded_year: Optional[int] = None

class Role(BaseModel):
    role_title: str
    level: str = Field(..., description="e.g., L5, Senior, Director")
    function: str = Field(..., description="e.g., Product, Eng, Sales")
    role_summary: str = Field(..., description="Summary of the role")

class Project(BaseModel):
    project_name: str
    project_outcome: str = Field(..., description="What was the outcome of the project")
    project_summary: str = Field(..., description="Summary of the project")
    topics: Optional[List[str]] = None

class Skill(BaseModel):
    skill_name: str
    category: str = Field(..., description="Technical, Domain, Soft,..")
    normalized: Optional[str] = Field(None, description="Canonicalized skill name,..")

class EducationInstitution(BaseModel):
    institution_name: str
    kind: Optional[str] = Field(None, description="University, College, Bootcamp, MOOC,..")
    location_id: Optional[str] = None

class Artifact(BaseModel):
    artifact_title: str
    artifact_kind: Literal["Repo", "Slide", "Paper", "Patent", "Design", "Demo", "PRD", "Dataset", "Other"] = Field(..., description="Repo, Slide, Paper, Patent, Design, Demo, PRD, Dataset, Other")
    artifact_summary: str = Field(..., description="Summary of the artifact")
    created_on: Optional[date] = None

class Location(BaseModel):
    city: Optional[str] = None
    region: Optional[str] = None
    country: str = Field(..., description="Country")
    timezone: Optional[str] = None

class Topic(BaseModel):
    topic_name: str = Field(..., description="Name of the topic")
    topic_summary: Optional[str] = None


# ============== METRIC CANONICALS & OBSERVATIONS ==============

# class MetricConcept(BaseModel):
#     """
#     Canonical KPI definition (the 'what was influenced / measured').
#     Examples: "Free-to-Paid upgrades", "Activation rate (D1)", "ARR", "Churn (90d)", "NPS".
#     """
#     metric_label: str = Field(..., description="Human-readable name, e.g., 'Activation (D1)' or 'ARR'")
#     description: Optional[str] = Field(None, description="What this measures and how")
#     unit: Optional[str] = Field(None, description="Canonical unit: %, users, USD, ms, score, pp, bps, etc.")
#     category: Optional[str] = Field(None, description="growth, retention, revenue, reliability, cx, cost...")

class MetricConcept(BaseModel): 
    """ Canonical KPI definition (the 'what was influenced / measured'). 
    Examples: "Free-to-Paid upgrades", "Activation rate (D1)", "ARR", "Churn (90d)", "NPS". """ 
    metric_label: str = Field(..., description="A name for the metric, e.g., 'Activation (D1)', 'ARR', 'Revenue','Growth',Churn (90d)', 'NPS', Sales, Revenue, ARR Growth, Churn, Cost improvement, Incidents, Budget, Presentations, Launches,Number of patents, User count, etc. Pretty much anything that a business tries to improve to become more profitable & liked.") 
    description: str = Field(..., description="What this metric measures and how") 
    unit: str = Field(..., description="A way to measure the metric: %, users, USD, ms, score, pp, bps, X, times, multiples etc. Any unit that is used to measure the metric.") 
    category: Optional[str] = Field(None, description="growth, retention, revenue, reliability, cx, cost, quality, engagement, conversion, operations...")
    target: Optional[float] = Field(None, description="Target value (if any)")
    note: Optional[str] = Field(None, description="Free text claim, e.g., 'post launch of SmartSave v2'")


class MetricObservation(BaseModel):
    """
    A single measured claim/observation about a MetricConcept for some window & segment.
    This reifies 'rich edges' as a node so we can attach time, scope, evidence, method, etc.
    """
    # Value semantics
    value: float = Field(..., description="The magnitude of the change driven in the associated Metric or MetricConcept")
    unit: str = Field(..., description="Unit used in this observation (can override MetricConcept.unit)")
    change_kind: Literal["absolute", "relative", "delta", "ratio", "other"] = Field(
        "absolute",
        description=(
            "'absolute' = value is the actual level (e.g., 42%) ; "
            "'relative' = value is a relative change (e.g., +12%); "
            "'delta' = absolute difference in same unit (e.g., +5 pp); "
            "'ratio' = value is a/b ; "
            "'other' = custom"
        )
    )
    direction: Optional[Literal["increase", "decrease", "maintained"]] = Field(
        None, description="Direction of change if applicable"
    )
    baseline: Optional[float] = Field(None, description="Starting value before the change (if known)")
    target: Optional[float] = Field(None, description="Target value (if any)")

    # Time window
    window_start: Optional[date] = None
    window_end: Optional[date] = None

# ============== IMPACT ENTITIES (new) ==============

class SALES(BaseModel):
    """
    First-class impact node for Sales.
    Use 'value' as the magnitude (level or change) and specify the 'unit'.
    'window' captures the time span or label (e.g., 'FY2024', '12 months').
    """
    value: float = Field(..., description="Magnitude (level or change) for sales")
    unit: str = Field(..., description="%, units, USD, etc.")
    window: str = Field(..., description="Time window label, e.g., 'Q1 2024', '12 months'")

class REVENUE(BaseModel):
    """
    First-class impact node for Revenue.
    """
    value: float = Field(..., description="Magnitude (level or change) for revenue")
    unit: str = Field(..., description="%, USD, INR, etc.")
    window: str = Field(..., description="Time window label, e.g., 'FY2023', 'H1 2025'")

class CHURN(BaseModel):
    """
    First-class impact node for Churn.
    """
    value: float = Field(..., description="Magnitude (level or change) for churn")
    unit: str = Field(..., description="%, pp, etc.")
    window: str = Field(..., description="Time window label, e.g., '90d', 'CY2024'")

class GROWTH(BaseModel):
    """
    First-class impact node for Growth (generic growth rate, users, ARR growth, etc.).
    """
    value: float = Field(..., description="Magnitude (level or change) for growth")
    unit: str = Field(..., description="%, x, users, etc.")
    window: str = Field(..., description="Time window label, e.g., 'YoY 2024', 'MoM (last 6m)'")

# ============== EDGE CLASSES ==============

class WORKED_AT(BaseModel):
    projects: List[str] = Field(default_factory=list, description="Project names (optional)")
    impact: List[str] = Field(..., description= "Impact created where the person worked")
    note: str = Field(..., description="Note of the work created")

class HELD_ROLE(BaseModel):
    projects: List[str] = Field(default_factory=list)
    impact: List[str] = Field(..., description= "Impact created in the role")
    note: Optional[str] = Field(None, description="Role notes")
    responsibilities: List[str] = Field(default_factory=list, description="Responsibilities of the role")

class CONTRIBUTED_TO(BaseModel):
    impact: List[str] = Field(..., description= "The ways Impact was created & the magnitude of the impact")
    note: List[str] = Field(..., description="How contributions were made")

class STUDIED_AT(BaseModel):
    program: str = Field(..., description="Program of the study")

class ROLE_HELD_AT(BaseModel):
    designation: str = Field(..., description="Designation of the role")
    duration: str = Field(..., description="Duration of the role")

class LOCATED_IN(BaseModel):
    location_id: str = Field(..., description="Location of the entity")

class HAS_SKILL(BaseModel):
    proficiency: Literal["Beginner", "Intermediate", "Advanced", "Expert"] = Field(...)

class RELATES_TO_ARTIFACT(BaseModel):
    note: str = Field(..., description="Note of the relation")

class USED_SKILL_IN(BaseModel):
    pass

class PRODUCED_ARTIFACT(BaseModel):
    pass

class EVIDENCED_BY(BaseModel):
    note: Optional[str] = Field(None, description="Why/how this artifact evidences the claim")

# ---- New generic metric edges ----
class CLAIMS(BaseModel):
    """
    Actor/Work claims a metric observation.
    Use from Person/Role/Project (and optionally Organization) to MetricObservation.
    """
    claims: List[str] = Field(..., description="Claims made at work")
    role: str = Field(..., description="e.g., PM, IC, Lead, Manager, etc.")
    note: Optional[str] = Field(..., description="Optional context for the claim")

class OF_METRIC(BaseModel):
    """
    (:MetricObservation)-[:OF_METRIC]->(:MetricConcept)
    Binds the observation to its canonical concept.
    """
    pass

class SCOPE_OF(BaseModel):
    """
    Optional: (:MetricObservation)-[:SCOPE_OF]->(:Organization|:Project|:Role|:Topic)
    Use when you want a graph pointer to the scope entity instead of (or in addition to) the string field.
    """
    note: Optional[str] = None


class ACHIEVED_IMPACT(BaseModel):
    """
    Generic edge to assert that an actor/work achieved a specific impact node (SALES/REVENUE/CHURN/GROWTH).
    Keep this minimal for easy emission by the LLM.
    """
    note: str = Field(..., description="How this impact was achieved (short)")

class MENTIONED_AT(BaseModel):
    """
    Relationship to capture the Organization or project where the topic was mentioned.
    """
    note: str = Field(..., description="Organization or role Where the topic was mentioned")

# ============== REGISTRIES ==============

entity_types = {
    "Person": Person,
    "Organization": Organization,
    "Role": Role,
    "Project": Project,
    "Skill": Skill,
    "EducationInstitution": EducationInstitution,
    "Artifact": Artifact,
    "Location": Location,
    "Topic": Topic,

    # KPI / Impact graph (existing)
    "MetricConcept": MetricConcept,
    "MetricObservation": MetricObservation,

    # Impact entities (new)
    "SALES": SALES,
    "REVENUE": REVENUE,
    "CHURN": CHURN,
    "GROWTH": GROWTH,
}

edge_types = {
    "WORKED_AT": WORKED_AT,
    "HELD_ROLE": HELD_ROLE,
    "CONTRIBUTED_TO": CONTRIBUTED_TO,
    "STUDIED_AT": STUDIED_AT,
    "LOCATED_IN": LOCATED_IN,
    "HAS_SKILL": HAS_SKILL,
    "RELATES_TO_ARTIFACT": RELATES_TO_ARTIFACT,
    "USED_SKILL_IN": USED_SKILL_IN,
    "PRODUCED_ARTIFACT": PRODUCED_ARTIFACT,
    "EVIDENCED_BY": EVIDENCED_BY,
    "ROLE_HELD_AT": ROLE_HELD_AT,
    "MENTIONED_AT": MENTIONED_AT,

    # Metric edges (existing)
    "CLAIMS": CLAIMS,
    "OF_METRIC": OF_METRIC,
    "SCOPE_OF": SCOPE_OF,

    # Impact edge (new)
    "ACHIEVED_IMPACT": ACHIEVED_IMPACT,
}

edge_type_map = {
    # Core
    ("Person", "Organization"): {"WORKED_AT"},
    ("Person", "Role"): {"HELD_ROLE"},
    ("Person", "Project"): {"CONTRIBUTED_TO"},
    ("Person", "EducationInstitution"): {"STUDIED_AT"},
    ("Person", "Location"): {"LOCATED_IN"},
    ("Organization", "Location"): {"LOCATED_IN"},
    ("Person", "Skill"): {"HAS_SKILL"},
    ("Skill", "Role"): {"USED_SKILL_IN"},
    ("Skill", "Project"): {"USED_SKILL_IN"},
    ("Role", "Organization"): {"ROLE_HELD_AT"},
    ("Topic", "Organization"): {"MENTIONED_AT"},
    ("Topic", "Role"): {"MENTIONED_AT"},

    # Artifacts
    ("Person", "Artifact"): {"PRODUCED_ARTIFACT"},
    ("Project", "Artifact"): {"PRODUCED_ARTIFACT", "RELATES_TO_ARTIFACT"},
    ("Role", "Artifact"): {"RELATES_TO_ARTIFACT"},
    ("MetricObservation", "Artifact"): {"EVIDENCED_BY"},

    # KPI / Impact graph (existing)
    ("Person", "MetricConcept"): {"ACHIEVED", "CLAIMS", "CONTRIBUTED_TO"},
    ("Role", "MetricConcept"): {"ACHIEVED", "CLAIMS", "CONTRIBUTED_TO"},
    ("Project", "MetricConcept"): {"ACHIEVED", "CLAIMS", "CONTRIBUTED_TO"},
    
    ("Person", "MetricObservation"): {"ACHIEVED", "CLAIMS", "EVIDENCED_BY", "CONTRIBUTED_TO"},
    ("Role", "MetricObservation"): {"ACHIEVED", "CLAIMS", "EVIDENCED_BY", "CONTRIBUTED_TO"},
    ("Project", "MetricObservation"): {"ACHIEVED", "CLAIMS", "EVIDENCED_BY", "CONTRIBUTED_TO"},
    
    ("MetricObservation", "MetricConcept"): {"OF_METRIC"},

    # Optional scoping (existing)
    ("MetricObservation", "Organization"): {"SCOPE_OF"},
    ("MetricObservation", "Project"): {"SCOPE_OF"},
    ("MetricObservation", "Role"): {"SCOPE_OF"},
    ("MetricObservation", "Topic"): {"SCOPE_OF"},

    # ===== Impact mappings (new) =====
    # Actors/work → Impact nodes
    ("Person", "SALES"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Role", "SALES"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Project", "SALES"): {"ACHIEVED_IMPACT", "CLAIMS"},
    
    ("Person", "REVENUE"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Role", "REVENUE"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Project", "REVENUE"): {"ACHIEVED_IMPACT", "CLAIMS"},
    
    ("Person", "CHURN"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Role", "CHURN"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Project", "CHURN"): {"ACHIEVED_IMPACT", "CLAIMS"},
    
    ("Person", "GROWTH"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Role", "GROWTH"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("Project", "GROWTH"): {"ACHIEVED_IMPACT", "CLAIMS"},
    
    # Impact nodes can be evidenced by artifacts (reuse existing edge)
    ("SALES", "Artifact"): {"EVIDENCED_BY"},
    ("REVENUE", "Artifact"): {"EVIDENCED_BY"},
    ("CHURN", "Artifact"): {"EVIDENCED_BY"},
    ("GROWTH", "Artifact"): {"EVIDENCED_BY"},

    ("SALES", "ORGANIZATION"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("REVENUE", "ORGANIZATION"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("CHURN", "ORGANIZATION"): {"ACHIEVED_IMPACT", "CLAIMS"},
    ("GROWTH", "ORGANIZATION"): {"ACHIEVED_IMPACT", "CLAIMS"}
}

__all__ = {"entity_types", "edge_types", "edge_type_map"}