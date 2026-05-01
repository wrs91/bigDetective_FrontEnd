from __future__ import annotations

from app.models import (
    BundleComponent,
    BundleOffer,
    PackagingPreviewRequest,
    PackagingResponse,
    RetailProduct,
    ViewDisplayCard,
)


def _match_channel(product: RetailProduct, channel: str) -> bool:
    return not product.supported_channels or channel in product.supported_channels


def _match_profile(product: RetailProduct, traveler_profile: str) -> bool:
    profile_tags = set(product.tags)
    return traveler_profile in profile_tags or "general" in profile_tags or not profile_tags


def _match_activity(product: RetailProduct, activity_code: str) -> bool:
    activity_tags = product.applicable_activity_codes
    return not activity_tags or activity_code in activity_tags


def _select_products(
    request: PackagingPreviewRequest, products: list[RetailProduct]
) -> tuple[list[RetailProduct], list[str]]:
    selected: list[RetailProduct] = []
    trace: list[str] = []
    selected_codes = set(request.selected_product_codes)

    for product in products:
        code_ok = not selected_codes or product.product_code in selected_codes
        channel_ok = _match_channel(product, request.channel)
        profile_ok = _match_profile(product, request.traveler_profile)
        activity_ok = _match_activity(product, request.activity_code)
        explicitly_selected = product.product_code in selected_codes if selected_codes else False
        effective_profile_ok = profile_ok or explicitly_selected

        if code_ok and channel_ok and effective_profile_ok and activity_ok and product.enabled:
            selected.append(product)
            trace.append(
                f"{product.product_code}: 被纳入打包候选 "
                f"(channel={request.channel}, profile={request.traveler_profile}, activity={request.activity_code})"
            )
        else:
            trace.append(
                f"{product.product_code}: 未纳入打包候选 "
                f"(enabled={product.enabled}, code_ok={code_ok}, channel_ok={channel_ok}, "
                f"profile_ok={effective_profile_ok}, activity_ok={activity_ok})"
            )

    return selected, trace


def build_packaging_result(
    request: PackagingPreviewRequest, products: list[RetailProduct]
) -> PackagingResponse:
    selected_products, trace = _select_products(request, products)
    components: list[BundleComponent] = []

    for product in selected_products:
        reason = f"来自产品管理，命中渠道 {request.channel} 与活动 {request.activity_code}"
        components.append(
            BundleComponent(
                product_id=product.id,
                product_code=product.product_code,
                name=product.name,
                category=product.category,
                sale_price=product.sale_price,
                reason=reason,
            )
        )

    original_amount = request.fare_info.total_fare + sum(item.sale_price for item in components)
    savings_amount = round(sum(item.sale_price for item in components) * 0.1, 2) if components else 0.0
    bundle_amount = round(original_amount - savings_amount, 2)

    bundle = BundleOffer(
        bundle_code=f"PKG-{request.channel.upper()}-{request.activity_code.upper()}",
        bundle_name="新零售推荐打包结果",
        target_scene=request.activity_code,
        original_amount=round(original_amount, 2),
        bundle_amount=bundle_amount,
        savings_amount=savings_amount,
        labels=[
            request.external_dependencies.channel_dict.get(request.channel, request.channel),
            request.external_dependencies.activity_dict.get(request.activity_code, request.activity_code),
        ],
        components=components,
    )

    view_display = [
        ViewDisplayCard(
            title=bundle.bundle_name,
            subtitle=f"{request.fare_info.origin}-{request.fare_info.destination} | {request.fare_info.cabin}",
            badge_texts=bundle.labels,
            highlight_price=f"{bundle.bundle_amount:.2f} {request.fare_info.currency}",
            items=[
                f"{component.name} ({component.category})"
                for component in bundle.components
            ],
        )
    ]

    trace.append(
        "打包模型输出给 View 展示的数据包含标题、标签、打包价和组件清单。"
    )

    return PackagingResponse(
        inbound_contract_name="ProductManagementToPackaging",
        outbound_contract_name="PackagingToView",
        bundles=[bundle],
        view_display=view_display,
        trace=trace,
    )
