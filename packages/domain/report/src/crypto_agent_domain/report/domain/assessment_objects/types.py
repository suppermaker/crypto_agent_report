from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class AssessmentMethod(BaseModel):
    interview: bool = True
    doc: bool = True
    site: bool = False
    config: bool = True
    tool: bool = False


class AssessmentObject(BaseModel):
    id: str
    name: str
    source: list[str] = Field(default_factory=list)
    methods: AssessmentMethod = Field(default_factory=AssessmentMethod)
    object_type: str | None = None
    channel_type: str | None = None
    application: str | None = None
    requirements: list[str] = Field(default_factory=list)
    related_assets: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class AssessmentObjectRegistry(BaseModel):
    physical: list[AssessmentObject] = Field(default_factory=list)
    network_channels: list[AssessmentObject] = Field(default_factory=list)
    device_computing: list[AssessmentObject] = Field(default_factory=list)
    applications: list[AssessmentObject] = Field(default_factory=list)
    app_users: list[AssessmentObject] = Field(default_factory=list)
    important_data: list[AssessmentObject] = Field(default_factory=list)
    non_repudiation_scenarios: list[AssessmentObject] = Field(default_factory=list)


RegistryKey = Literal[
    "physical",
    "network_channels",
    "device_computing",
    "applications",
    "app_users",
    "important_data",
    "non_repudiation_scenarios",
]
