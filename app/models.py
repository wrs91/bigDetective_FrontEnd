from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


ProductCategory = Literal["fare", "baggage", "seat", "lounge", "meal", "wifi", "insurance"]
TravelerProfile = Literal["general", "business", "family", "leisure", "student"]


class RetailProductBase(BaseModel):
    product_code: str
    name: str
    description: str = ""
    category: ProductCategory
    enabled: bool = True
    sale_price: float
    currency: str = "CNY"
    supported_channels: list[str] = Field(default_factory=list)
    applicable_activity_codes: list[str] = Field(default_factory=list)
    traveler_profiles: list[TravelerProfile] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)


class RetailProductCreate(RetailProductBase):
    pass


class RetailProductUpdate(RetailProductBase):
    pass


class RetailProduct(RetailProductBase):
    id: str


class ProductListResponse(BaseModel):
    total: int
    items: list[RetailProduct]


class FareInfo(BaseModel):
    fare_id: str
    origin: str
    destination: str
    cabin: str
    booking_class: str
    fare_family: str
    base_fare: float
    taxes: float
    total_fare: float
    currency: str = "CNY"


class ODServiceInfo(BaseModel):
    od_key: str
    trip_type: str
    route_type: str
    passenger_count: int = 1
    service_tags: list[str] = Field(default_factory=list)


class ExternalDependencies(BaseModel):
    tag_dict: dict[str, str] = Field(default_factory=dict)
    channel_dict: dict[str, str] = Field(default_factory=dict)
    activity_dict: dict[str, str] = Field(default_factory=dict)


class PackagingPreviewRequest(BaseModel):
    request_id: str
    channel: str
    activity_code: str
    traveler_profile: TravelerProfile = "general"
    selected_product_codes: list[str] = Field(default_factory=list)
    fare_info: FareInfo
    od_service: ODServiceInfo
    external_dependencies: ExternalDependencies


class BundleComponent(BaseModel):
    product_id: str
    product_code: str
    name: str
    category: ProductCategory
    sale_price: float
    reason: str


class BundleOffer(BaseModel):
    bundle_code: str
    bundle_name: str
    target_scene: str
    original_amount: float
    bundle_amount: float
    savings_amount: float
    labels: list[str] = Field(default_factory=list)
    components: list[BundleComponent] = Field(default_factory=list)


class ViewDisplayCard(BaseModel):
    title: str
    subtitle: str
    badge_texts: list[str] = Field(default_factory=list)
    highlight_price: str
    items: list[str] = Field(default_factory=list)


class PackagingResponse(BaseModel):
    inbound_contract_name: str
    outbound_contract_name: str
    bundles: list[BundleOffer]
    view_display: list[ViewDisplayCard]
    trace: list[str]


class FieldDefinition(BaseModel):
    field: str
    type: str
    required: bool
    description: str


class ModuleContract(BaseModel):
    name: str
    source_module: str
    target_module: str
    description: str
    fields: list[FieldDefinition]
    sample_payload: Any


class ContractsResponse(BaseModel):
    focus_modules: list[str]
    note: str
    contracts: list[ModuleContract]
    sample_preview_request: PackagingPreviewRequest
