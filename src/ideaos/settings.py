"""Process settings with safe defaults."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class IdeaOSConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="IDEAOS_",
        frozen=True,
        extra="forbid",
        populate_by_name=True,
    )

    enabled: bool = True
    service_name: str = "ideaos"

    # EIE commercial-evidence provider. Transport configuration and signing
    # remain owned by Gate_SDK's GATE_URL / L9_* environment contract.
    eie_tenant_id: str = "ideaos"
    eie_timeout_ms: int = 25_000
    eie_consensus_threshold: float = 0.65
    eie_max_variations: int = 3

    def validate_safe(self) -> list[str]:
        warnings: list[str] = []
        if not self.enabled:
            warnings.append("capability disabled via IDEAOS_ENABLED=false")
        if not self.eie_tenant_id.strip():
            warnings.append("IDEAOS_EIE_TENANT_ID is blank")
        if self.eie_timeout_ms <= 0:
            warnings.append("IDEAOS_EIE_TIMEOUT_MS must be positive")
        if not 0.0 <= self.eie_consensus_threshold <= 1.0:
            warnings.append("IDEAOS_EIE_CONSENSUS_THRESHOLD must be between 0 and 1")
        if not 1 <= self.eie_max_variations <= 5:
            warnings.append("IDEAOS_EIE_MAX_VARIATIONS must be between 1 and 5")
        return warnings


@lru_cache
def get_example_config() -> IdeaOSConfig:
    return IdeaOSConfig()
