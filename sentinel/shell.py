"""Read-only screen adapter for the SNT-006 shell."""

from dataclasses import dataclass
from typing import Protocol

from .interfaces import ValidationIssue
from .schemas import RiskEstimate


@dataclass(frozen=True)
class ScreenResponse:
    message: str
    example: bool
    issue: ValidationIssue | None = None
    risk: RiskEstimate | None = None


class ScreenService(Protocol):
    def load(self, screen: str) -> ScreenResponse: ...


class ExampleScreens:
    empty_messages = {
        "Overview": "No shift activity to summarise.",
        "Imports": "No import batches to display.",
        "Exceptions": "No observed cases to review.",
        "Shift Planner": "No proposed shift plan to review.",
        "Outcomes": "No approved work or verified findings to display.",
        "Evaluation": "No saved benchmark runs to compare.",
    }

    def load(self, screen: str) -> ScreenResponse:
        if screen == "Exceptions":
            risk = RiskEstimate(probability=None, model_version=None, feature_version="example",
                                calibration="unchecked", unavailable_reason="No fitted model is connected.")
            return ScreenResponse(self.empty_messages[screen], example=True, risk=risk)
        if screen == "Imports":
            issue = ValidationIssue(field="unit", row=1, code="missing_unit",
                                    message="Supply the quantity unit before confirming an import.")
            return ScreenResponse(self.empty_messages[screen], example=True, issue=issue)
        return ScreenResponse(self.empty_messages[screen], example=True)
