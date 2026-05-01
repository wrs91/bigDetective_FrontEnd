from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.models import EvaluationInput, EvaluationResult, Rule, RuleAction


@dataclass
class MatchResult:
    matched: bool
    trace: list[str]


def _value_from_context(payload: EvaluationInput, field: str) -> Any:
    data = payload.model_dump()
    if field in data:
        return data[field]
    return payload.attributes.get(field)


def _compare(actual: Any, operator: str, expected: Any) -> bool:
    if operator == "eq":
        return actual == expected
    if operator == "neq":
        return actual != expected
    if operator == "gt":
        return actual is not None and actual > expected
    if operator == "gte":
        return actual is not None and actual >= expected
    if operator == "lt":
        return actual is not None and actual < expected
    if operator == "lte":
        return actual is not None and actual <= expected
    if operator == "in":
        if expected is None:
            return False
        return actual in expected
    if operator == "contains":
        if actual is None:
            return False
        return expected in actual
    return False


def evaluate_rule(payload: EvaluationInput, rule: Rule) -> MatchResult:
    outcomes: list[bool] = []
    trace: list[str] = []

    for condition in rule.condition_group.conditions:
        actual = _value_from_context(payload, condition.field)
        matched = _compare(actual, condition.operator, condition.value)
        outcomes.append(matched)
        status = "matched" if matched else "not matched"
        trace.append(
            f"{rule.name}: {condition.field} {condition.operator} {condition.value} -> {status} (actual={actual})"
        )

    if not outcomes:
        return MatchResult(matched=True, trace=[f"{rule.name}: no conditions, matched by default"])

    matched = all(outcomes) if rule.condition_group.logic == "all" else any(outcomes)
    return MatchResult(matched=matched, trace=trace)


def evaluate_rules(payload: EvaluationInput, rules: list[Rule]) -> EvaluationResult:
    ordered_rules = sorted(
        [rule for rule in rules if rule.enabled],
        key=lambda item: (-item.priority, item.id),
    )
    matched_rules: list[Rule] = []
    actions: list[RuleAction] = []
    trace: list[str] = []

    for rule in ordered_rules:
        result = evaluate_rule(payload, rule)
        trace.extend(result.trace)
        if result.matched:
            matched_rules.append(rule)
            actions.extend(rule.actions)

    return EvaluationResult(
        matched_rule_ids=[rule.id for rule in matched_rules],
        matched_rules=matched_rules,
        actions=actions,
        trace=trace,
    )
