from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


Operator = Literal["eq", "neq", "gt", "gte", "lt", "lte", "in", "contains"]
ConditionLogic = Literal["all", "any"]
ActionType = Literal[
    "fare_discount",
    "ancillary_bundle",
    "bonus_miles",
    "seat_offer",
    "upgrade_offer",
    "message",
]

SUPPORTED_FIELDS = [
    "channel",
    "market",
    "origin",
    "destination",
    "trip_type",
    "cabin",
    "fare_family",
    "member_tier",
    "booking_days_before_departure",
    "passenger_type",
    "passenger_count",
    "basket_total",
    "currency",
    "route_group",
    "corporate_account",
    "itinerary_tags",
]


class Condition(BaseModel):
    field: str = Field(..., description="Offer context field name to evaluate")
    operator: Operator
    value: Any


class ConditionGroup(BaseModel):
    logic: ConditionLogic = "all"
    conditions: list[Condition] = Field(default_factory=list)


class RuleAction(BaseModel):
    type: ActionType
    label: str
    value: Any


class RuleBase(BaseModel):
    name: str
    description: str = ""
    scene: str = Field(..., description="Offer scene such as pricing, bundling or loyalty")
    enabled: bool = True
    priority: int = 100
    condition_group: ConditionGroup
    actions: list[RuleAction] = Field(default_factory=list)


class RuleCreate(RuleBase):
    pass


class RuleUpdate(RuleBase):
    pass


class Rule(RuleBase):
    id: str


class RuleListResponse(BaseModel):
    total: int
    items: list[Rule]


class EvaluationInput(BaseModel):
    channel: str = "direct_web"
    market: str = "CN"
    origin: str = "PVG"
    destination: str = "SIN"
    trip_type: str = "international"
    cabin: str = "economy"
    fare_family: str = "standard"
    member_tier: str = "silver"
    booking_days_before_departure: int = 21
    passenger_type: str = "adult"
    passenger_count: int = 1
    basket_total: float = 1200.0
    currency: str = "CNY"
    route_group: str = "asia_short_haul"
    corporate_account: bool = False
    itinerary_tags: list[str] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)


class EvaluationResult(BaseModel):
    matched_rule_ids: list[str]
    matched_rules: list[Rule]
    actions: list[RuleAction]
    trace: list[str]


class MetaResponse(BaseModel):
    operators: list[str]
    action_types: list[str]
    supported_fields: list[str]
    sample_input: EvaluationInput

    @classmethod
    def sample(cls) -> "MetaResponse":
        return cls(
            operators=["eq", "neq", "gt", "gte", "lt", "lte", "in", "contains"],
            action_types=[
                "fare_discount",
                "ancillary_bundle",
                "bonus_miles",
                "seat_offer",
                "upgrade_offer",
                "message",
            ],
            supported_fields=SUPPORTED_FIELDS,
            sample_input=EvaluationInput(
                channel="direct_web",
                market="CN",
                origin="PVG",
                destination="LHR",
                trip_type="international",
                cabin="business",
                fare_family="flex",
                member_tier="gold",
                booking_days_before_departure=45,
                passenger_type="adult",
                passenger_count=1,
                basket_total=8200,
                currency="CNY",
                route_group="long_haul",
                corporate_account=False,
                itinerary_tags=["premium", "vip"],
            ),
        )
