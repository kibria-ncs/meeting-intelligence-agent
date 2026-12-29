from pydantic import BaseModel, Field


class Participant(BaseModel):
    name: str
    role: str | None = None


class ParticipantsResult(BaseModel):
    participants: list[Participant] = Field(default_factory=list)


class SummaryResult(BaseModel):
    summary: str = ""
    key_points: list[str] = Field(default_factory=list)


class Decision(BaseModel):
    title: str
    detail: str = ""
    decided_by: list[str] = Field(default_factory=list)


class DecisionsResult(BaseModel):
    decisions: list[Decision] = Field(default_factory=list)


class ActionItem(BaseModel):
    task: str
    owner: str | None = None
    deadline: str | None = None


class ActionItemsResult(BaseModel):
    action_items: list[ActionItem] = Field(default_factory=list)


class OwnerAssignment(BaseModel):
    task: str
    owner: str


class OwnersResult(BaseModel):
    owners: list[OwnerAssignment] = Field(default_factory=list)


class Deadline(BaseModel):
    item: str
    date: str
    owner: str | None = None


class DeadlinesResult(BaseModel):
    deadlines: list[Deadline] = Field(default_factory=list)


class UnresolvedTopic(BaseModel):
    topic: str
    context: str = ""


class UnresolvedTopicsResult(BaseModel):
    topics: list[UnresolvedTopic] = Field(default_factory=list)


class PreReadItem(BaseModel):
    item: str
    owner: str | None = None
    deadline: str | None = None


class PreReadResult(BaseModel):
    due_items: list[PreReadItem] = Field(default_factory=list)
    open_topics: list[str] = Field(default_factory=list)
    decisions_context: list[str] = Field(default_factory=list)
    suggested_reading: list[str] = Field(default_factory=list)
    notes: str = ""
