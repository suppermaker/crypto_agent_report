from __future__ import annotations

from collections.abc import Iterable

from .schema import FIELD_DEFINITIONS
from .types import LegacyProjection, ResolvedClaim

_CHAPTER2_FIELDS = {
    "aBusinessSituation": "section_2_1",
    "bNetworkTopology": "section_2_2",
    "cPhysicalEnvironmentSecurity": "section_2_3_1",
    "cNetworkCommunicationSecurity": "section_2_3_2",
    "cDeviceComputingSecurity": "section_2_3_3",
    "cApplicationDataSecurity": "section_2_3_4",
    "dSystemAssetPhysicalEnvironmentName": "section_2_4_1",
    "dSystemAssetPhysicalEnvironment": "section_2_4_1",
    "dSystemAssetSecurityFacilities": "section_2_4_2",
    "dSystemAssetPasswordProducts": "section_2_4_3",
    "dSystemAssetServers": "section_2_4_4",
    "dSystemAssetNetworkSecurityDevices": "section_2_4_5",
    "dSystemAssetNetworkChannels": "section_2_4_5",
    "dSystemAssetDatabaseManagementSystem": "section_2_4_6",
    "dSystemAssetCriticalBusinessApplications": "section_2_4_7",
    "dSystemAssetApplicationUsers": "section_2_4_7",
    "dSystemAssetSystemImportantData": "section_2_4_8",
    "dSystemAssetNonRepudiationScenarios": "section_2_4_8",
    "dSystemAssetSecurityManagementDocuments": "section_2_4_9",
    "dSystemAssetPersonnelManagement": "section_2_4_10",
    "eSystemAssetPasswordServiceProvider": "section_2_5",
    "fPreviousPasswordAssessment": "section_2_7",
}


def project_legacy(claims: Iterable[ResolvedClaim]) -> LegacyProjection:
    merged_info: dict[str, object] = {}
    core_info: dict[str, object] = {}
    key_info: dict[str, object] = {}
    chapter2: dict[str, dict[str, object]] = {}
    team_members: dict[str, dict[str, object]] = {}
    for claim in claims:
        if claim.status != "accepted":
            continue
        definition = FIELD_DEFINITIONS.get(claim.field_path)
        if definition is None:
            raise ValueError(f"unknown field cannot be projected: {claim.field_path}")
        _assign(merged_info, definition.field_path, claim.value, definition.cardinality)
        if definition.legacy_section == "":
            _assign(key_info, definition.legacy_key, claim.value, definition.cardinality)
        elif definition.legacy_section == "核心信息表":
            _assign(core_info, definition.legacy_key, claim.value, definition.cardinality)
        elif definition.legacy_section == "被测系统核心信息":
            chapter_id = _CHAPTER2_FIELDS[definition.legacy_key]
            _assign(chapter2.setdefault(chapter_id, {}), definition.legacy_key, claim.value, definition.cardinality)
        else:
            _assign(key_info, definition.legacy_key, claim.value, definition.cardinality)
            if definition.legacy_section == "测评项目组成员" and claim.entity_id:
                team_members.setdefault(claim.entity_id, {"entity_id": claim.entity_id})[
                    definition.legacy_key
                ] = claim.value
    if team_members:
        key_info["assessment_team_members"] = [team_members[key] for key in sorted(team_members)]
    return LegacyProjection(
        merged_info=merged_info,
        core_info=core_info,
        key_info=key_info,
        system_key_info_chapter2=chapter2,
    )


def _assign(target: dict[str, object], key: str, value: object, cardinality: str) -> None:
    if cardinality != "entity_property_many":
        target[key] = value
        return
    existing = target.setdefault(key, [])
    if not isinstance(existing, list):
        raise ValueError(f"multi-entity projection collides with scalar field: {key}")
    existing.append(value)
