from typing import Literal
from pydantic import BaseModel, Field


class ProposalBrief(BaseModel):
    claim: str = Field(description="Core idea or decision being proposed in one clear sentence.")
    target_user: str = Field(description="Who the primary user, customer, or stakeholder is.")
    key_assumptions: list[str] = Field(
        description="Critical assumptions that must hold true for the proposal to work."
    )
    constraints: list[str] = Field(
        description="Budget, timeline, technical, or regulatory constraints mentioned or implied."
    )
    success_criteria: list[str] = Field(
        description="How success or viability would be measured."
    )


class AdvocateMemo(BaseModel):
    role: Literal[
        "Feasibility & Engineering Advocate",
        "User & Adoption Advocate",
        "Cost & Risk Advocate",
        "Falsification Advocate",
    ]
    stance: Literal["Constructive Pushback", "Serious Concern", "Blocker"]
    primary_objection: str = Field(
        description="The sharpest single critique from this advocate's lens."
    )
    hidden_assumption: str = Field(
        description="A specific assumption the proposal takes for granted without proof."
    )
    falsification_test: str = Field(
        description="A concrete, low-cost experiment or check to test if this objection is real."
    )
    severity: Literal["Low", "Medium", "High"]


class PanelVerdict(BaseModel):
    verdict: Literal["Proceed", "Refine Before Building", "High Risk - Validate First"]
    summary: str = Field(
        description="Concise non-averaging synthesis of where advocates agree and clash."
    )
    top_risks: list[str] = Field(
        description="Highest-severity risks ranked from most critical to least."
    )
    must_verify_first: list[str] = Field(
        description="Top actionable checks or validation steps before committing major effort."
    )