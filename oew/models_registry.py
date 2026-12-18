"""
OEW Model Registry and Assignment Policies
"""

import json
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class ModelConfig:
    model_id: str
    provider: str
    context_length: int
    reasoning_tier: int  # e.g., 1 (fast/cheap) to 3 (deep reasoning)
    supports_tool_calling: bool = True
    cost_tier: str = "standard"  # "economy", "standard", "premium"
    supported_runtimes: List[str] = field(default_factory=lambda: ["openhands", "mock"])
    availability_status: str = "available"  # "available", "degraded", "offline"

class ModelRegistry:
    """
    Manages available model configurations and provides assignment,
    automatic selection, and explicit fallback policies.
    """

    def __init__(self):
        self.models: Dict[str, ModelConfig] = {}

    def register_model(self, config: ModelConfig):
        if config.model_id in self.models:
            raise ValueError(f"ModelConfig with ID '{config.model_id}' already registered.")
        self.models[config.model_id] = config

    def get_model(self, model_id: str) -> Optional[ModelConfig]:
        return self.models.get(model_id)

    def list_models(self) -> List[ModelConfig]:
        return list(self.models.values())

    def select_model_automatically(
        self,
        min_context: int = 4096,
        min_reasoning_tier: int = 1,
        requires_tools: bool = True,
        preferred_cost_tier: Optional[str] = None
    ) -> Optional[str]:
        """
        Automatic model selection based on task capability requirements.
        Never overrides manual assignments.
        """
        candidates = []
        for model in self.models.values():
            if model.availability_status != "available":
                continue
            if model.context_length < min_context:
                continue
            if model.reasoning_tier < min_reasoning_tier:
                continue
            if requires_tools and not model.supports_tool_calling:
                continue
            candidates.append(model)

        if not candidates:
            return None

        # Sort by cost tier / reasoning tier
        cost_precedence = {"economy": 1, "standard": 2, "premium": 3}
        if preferred_cost_tier and preferred_cost_tier in cost_precedence:
            matching_cost = [c for c in candidates if c.cost_tier == preferred_cost_tier]
            if matching_cost:
                candidates = matching_cost

        # Default selection: highest reasoning tier, then lowest cost
        candidates.sort(key=lambda m: (m.reasoning_tier, -cost_precedence.get(m.cost_tier, 2)), reverse=True)
        return candidates[0].model_id

    def get_fallback_model(
        self,
        primary_model_id: str,
        min_context: int = 4096,
        min_reasoning_tier: int = 1,
        requires_tools: bool = True
    ) -> Optional[str]:
        """
        Explicit fallback policy: finds an available alternative model that
        satisfies the original task's minimum capability requirements.
        """
        for model_id, model in self.models.items():
            if model_id == primary_model_id:
                continue
            if model.availability_status != "available":
                continue
            if model.context_length < min_context:
                continue
            if model.reasoning_tier < min_reasoning_tier:
                continue
            if requires_tools and not model.supports_tool_calling:
                continue
            return model_id
        return None
