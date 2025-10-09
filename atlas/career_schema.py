from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import date

# =========================================================
# =============== ENTITIES (Nodes, timeless) ==============
# =========================================================

class Person(BaseModel):
    full_name: str
    headline: Optional[str] = None
    emails: Optional[List[str]] = None
    phones: Optional[List[str]] = None
    nationality: Optional[str] = None
    birth_date: Optional[date] = None
    external_id: Optional[str] = Field(None, description="Caller-assigned ID (not Graphiti uuid)")

class Organization(BaseModel):
    org_name: str
    org_kind: Optional[str] = Field(None, description="Company, University, NGO, Gov, etc.")
    industry: Optional[str] = None
    size: Optional[str] = None
    founded_year: Optional[int] = None
    external_id: Optional[str] = None

class Role(BaseModel):
    role_title: str
    level: Optional[str] = Field(None, description="e.g., L5, Senior, Director")
    function: Optional[str] = Field(None, description="e.g., Product, Eng, Sales")
    role_summary: Optional[str] = None
    external_id: Optional[str] = None

class Project(BaseModel):
    project_name: str
    project_summary: Optional[str] = None
    topics: Optional[List[str]] = None
    external_id: Optional[str] = None

class Skill(BaseModel):
    skill_name: str
    category: Optional[str] = Field(None, description="Technical, Domain, Soft")
    normalized: Optional[str] = Field(None, description="Canonicalized skill name")
    external_id: Optional[str] = None

class EducationInstitution(BaseModel):
    institution_name: str
    kind: Optional[str] = Field(None, description="University, College, Bootcamp, MOOC")
    location_id: Optional[str] = None
    external_id: Optional[str] = None

class Artifact(BaseModel):
    artifact_title: str
    artifact_kind: Literal["Repo", "Slide", "Paper", "Patent", "Design", "Demo", "PRD", "Dataset", "Other"]
    url: Optional[str] = None  # NOTE: use str to avoid OpenAI 'uri' schema format rejection
    artifact_summary: Optional[str] = None
    created_on: Optional[date] = None
    external_id: Optional[str] = None

class Location(BaseModel):
    city: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    timezone: Optional[str] = None
    external_id: Optional[str] = None

class Topic(BaseModel):
    topic_name: str
    topic_summary: Optional[str] = None
    external_id: Optional[str] = None

# =========================================================
# ============== OPTIONAL REIFIED EPISODE NODES ===========
# =========================================================

class EmploymentEpisode(BaseModel):
    department: Optional[str] = None
    employment_type: Optional[Literal["Full-time", "Part-time", "Contract", "Intern", "Consultant", "Founder"]] = None
    scope: Optional[str] = Field(None, description="Team size, markets owned, budget, etc.")
    external_id: Optional[str] = None

class ProjectContributionEpisode(BaseModel):
    capacity: Optional[str] = Field(None, description="Lead, IC, Reviewer, Maintainer")
    responsibilities: Optional[List[str]] = None
    outcomes: Optional[List[str]] = None
    external_id: Optional[str] = None

class EducationEpisode(BaseModel):
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    grade: Optional[str] = None
    activities: Optional[List[str]] = None
    external_id: Optional[str] = None

class MentorshipEpisode(BaseModel):
    mentorship_context: Optional[str] = None
    goals: Optional[List[str]] = None
    external_id: Optional[str] = None

class ReportingLineEpisode(BaseModel):
    external_id: Optional[str] = None

class EventAttendanceEpisode(BaseModel):
    event_name: str
    event_role: Optional[str] = Field(None, description="Speaker, Attendee, Organizer")
    event_notes: Optional[str] = None
    external_id: Optional[str] = None

class RelocationEpisode(BaseModel):
    reason: Optional[str] = None
    external_id: Optional[str] = None

# =========================================================
# ==================== STAR STORY NODE ====================
# =========================================================

class STARSituation(BaseModel):
    context_text: str
    stakeholders: Optional[List[str]] = None
    blockers: Optional[List[str]] = None

class STARTask(BaseModel):
    objective: str
    scope: Optional[str] = None
    constraints: Optional[List[str]] = None

class STARAction(BaseModel):
    actions: List[str]
    skills_applied_ids: Optional[List[str]] = None
    principles: Optional[List[str]] = None
    artifacts_ids: Optional[List[str]] = None

class STARResult(BaseModel):
    outcomes: List[str]
    lessons: Optional[List[str]] = None

class STARStory(BaseModel):
    person_id: str
    story_title: str
    situation: STARSituation
    task: STARTask
    action: STARAction
    result: STARResult
    organization_id: Optional[str] = None
    role_id: Optional[str] = None
    project_id: Optional[str] = None
    topic_ids: Optional[List[str]] = None
    location_id: Optional[str] = None
    seniority_signal: Optional[Literal["IC", "Lead", "Manager", "Director", "VP", "C-suite"]] = None
    story_tags: Optional[List[str]] = None
    external_id: Optional[str] = None

# =========================================================
# ================== EDGE CLASSES (Labels) ================
# (Edges are temporal in Graphiti via valid_at/invalid_at)
# =========================================================

class WORKED_AT(BaseModel):
    """Person worked at Organization (temporal via Graphiti)."""
    pass

class HELD_ROLE(BaseModel):
    """Person held Role (temporal)."""
    pass

class CONTRIBUTED_TO(BaseModel):
    """Person contributed to Project (temporal)."""
    capacity: Optional[str] = None

class STUDIED_AT(BaseModel):
    """Person studied at Institution (temporal)."""
    program: Optional[str] = None

class REPORTED_TO(BaseModel):
    """Person reported to another Person (temporal)."""
    organization_id: Optional[str] = None

class MENTORED(BaseModel):
    """Mentor–mentee relationship (temporal)."""
    mentorship_context: Optional[str] = None

class LOCATED_IN(BaseModel):
    """Entity located in Location (temporal for Person/Org if needed)."""
    pass

class ATTENDED_EVENT(BaseModel):
    """Person attended an event (temporal)."""
    event_role: Optional[str] = None
    event_notes: Optional[str] = None

# -------- Timeless contextual edges --------

class HAS_SKILL(BaseModel):
    proficiency: Optional[Literal["Beginner", "Intermediate", "Advanced", "Expert"]] = None

class TAGGED_WITH(BaseModel):
    pass

class RELATES_TO_ARTIFACT(BaseModel):
    note: Optional[str] = None

# -------- Episode wiring edges (usually timeless) --------

class HAS_EPISODE(BaseModel):
    pass

class OCCURRED_AT(BaseModel):
    pass

class EPISODE_ROLE(BaseModel):
    pass

class EPISODE_PROJECT(BaseModel):
    pass

class USED_SKILL_IN(BaseModel):
    pass

class PRODUCED_ARTIFACT(BaseModel):
    pass

class EVIDENCED_BY(BaseModel):
    pass

class STORY_CONTEXT(BaseModel):
    pass

# =========================================================
# ===================== REGISTRIES ========================
# =========================================================

entity_types = {
    # Core identity
    'Person': Person,
    'Organization': Organization,
    'Role': Role,
    'Project': Project,
    'Skill': Skill,
    'EducationInstitution': EducationInstitution,
    'Artifact': Artifact,
    'Location': Location,
    'Topic': Topic,

    # Episodes (optional, for rich narratives)
    'EmploymentEpisode': EmploymentEpisode,
    'ProjectContributionEpisode': ProjectContributionEpisode,
    'EducationEpisode': EducationEpisode,
    'MentorshipEpisode': MentorshipEpisode,
    'ReportingLineEpisode': ReportingLineEpisode,
    'EventAttendanceEpisode': EventAttendanceEpisode,
    'RelocationEpisode': RelocationEpisode,

    # STAR narratives
    'STARStory': STARStory,
}

edge_types = {
    # Temporal edges (Graphiti will carry valid_at/invalid_at)
    'WORKED_AT': WORKED_AT,
    'HELD_ROLE': HELD_ROLE,
    'CONTRIBUTED_TO': CONTRIBUTED_TO,
    'STUDIED_AT': STUDIED_AT,
    'REPORTED_TO': REPORTED_TO,
    'MENTORED': MENTORED,
    'LOCATED_IN': LOCATED_IN,
    'ATTENDED_EVENT': ATTENDED_EVENT,

    # Timeless context edges
    'HAS_SKILL': HAS_SKILL,
    'TAGGED_WITH': TAGGED_WITH,
    'RELATES_TO_ARTIFACT': RELATES_TO_ARTIFACT,

    # Episode wiring
    'HAS_EPISODE': HAS_EPISODE,
    'OCCURRED_AT': OCCURRED_AT,
    'EPISODE_ROLE': EPISODE_ROLE,
    'EPISODE_PROJECT': EPISODE_PROJECT,
    'USED_SKILL_IN': USED_SKILL_IN,
    'PRODUCED_ARTIFACT': PRODUCED_ARTIFACT,
    'EVIDENCED_BY': EVIDENCED_BY,
    'STORY_CONTEXT': STORY_CONTEXT,
}

# =========================================================
# =============== CANONICAL EDGE TYPE MAP =================
# =========================================================

edge_type_map = {
    # -------- Direct temporal model (no episodes) --------
    ('Person', 'Organization'): ['WORKED_AT'],
    ('Person', 'Role'): ['HELD_ROLE'],
    ('Person', 'Project'): ['CONTRIBUTED_TO'],
    ('Person', 'EducationInstitution'): ['STUDIED_AT'],
    ('Person', 'Person'): ['REPORTED_TO', 'MENTORED'],
    ('Person', 'Location'): ['LOCATED_IN'],

    # -------- Timeless attribute/context links -----------
    ('Person', 'Skill'): ['HAS_SKILL'],
    ('Project', 'Topic'): ['TAGGED_WITH'],
    ('STARStory', 'Topic'): ['TAGGED_WITH'],
    ('Artifact', 'Topic'): ['TAGGED_WITH'],
    ('STARStory', 'Artifact'): ['RELATES_TO_ARTIFACT'],
    ('Project', 'Artifact'): ['RELATES_TO_ARTIFACT'],

    # -------- Episode wiring (rich narrative) ------------
    ('Person', 'EmploymentEpisode'): ['HAS_EPISODE'],
    ('Person', 'ProjectContributionEpisode'): ['HAS_EPISODE'],
    ('Person', 'EducationEpisode'): ['HAS_EPISODE'],
    ('Person', 'MentorshipEpisode'): ['HAS_EPISODE'],
    ('Person', 'ReportingLineEpisode'): ['HAS_EPISODE'],
    ('Person', 'EventAttendanceEpisode'): ['HAS_EPISODE'],
    ('Person', 'RelocationEpisode'): ['HAS_EPISODE'],
    ('Person', 'STARStory'): ['HAS_EPISODE'],

    ('EmploymentEpisode', 'Organization'): ['OCCURRED_AT'],
    ('EmploymentEpisode', 'Role'): ['EPISODE_ROLE'],
    ('EmploymentEpisode', 'Location'): ['OCCURRED_AT'],

    ('ProjectContributionEpisode', 'Project'): ['EPISODE_PROJECT'],
    ('ProjectContributionEpisode', 'Organization'): ['OCCURRED_AT'],
    ('ProjectContributionEpisode', 'Role'): ['EPISODE_ROLE'],
    ('ProjectContributionEpisode', 'Location'): ['OCCURRED_AT'],

    ('EducationEpisode', 'EducationInstitution'): ['OCCURRED_AT'],
    ('EducationEpisode', 'Location'): ['OCCURRED_AT'],

    ('MentorshipEpisode', 'Person'): ['REPORTED_TO'],
    ('ReportingLineEpisode', 'Person'): ['REPORTED_TO'],

    ('EventAttendanceEpisode', 'Location'): ['OCCURRED_AT'],
    ('RelocationEpisode', 'Location'): ['OCCURRED_AT'],

    ('EmploymentEpisode', 'Skill'): ['USED_SKILL_IN'],
    ('ProjectContributionEpisode', 'Skill'): ['USED_SKILL_IN'],
    ('STARStory', 'Skill'): ['USED_SKILL_IN'],

    ('EmploymentEpisode', 'Artifact'): ['PRODUCED_ARTIFACT', 'EVIDENCED_BY'],
    ('ProjectContributionEpisode', 'Artifact'): ['PRODUCED_ARTIFACT', 'EVIDENCED_BY'],
    ('STARStory', 'Artifact'): ['PRODUCED_ARTIFACT', 'EVIDENCED_BY'],

    ('STARStory', 'Organization'): ['STORY_CONTEXT'],
    ('STARStory', 'Role'): ['STORY_CONTEXT'],
    ('STARStory', 'Project'): ['STORY_CONTEXT'],
    ('STARStory', 'Location'): ['STORY_CONTEXT'],
}

__all__ = ["entity_types", "edge_types", "edge_type_map"]
