from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

from app.models import (
    ContractsResponse,
    ExternalDependencies,
    FareInfo,
    FieldDefinition,
    ModuleContract,
    ODServiceInfo,
    PackagingPreviewRequest,
    ProductListResponse,
    RetailProduct,
    RetailProductCreate,
    RetailProductUpdate,
)


DATA_DIR = Path(__file__).resolve().parent / "data"
PRODUCTS_FILE = DATA_DIR / "products.json"
SEED_PRODUCTS_FILE = DATA_DIR / "seed_products.json"


class RetailRepository:
    def __init__(
        self,
        data_file: Path = PRODUCTS_FILE,
        seed_file: Path = SEED_PRODUCTS_FILE,
    ) -> None:
        self.data_file = data_file
        self.seed_file = seed_file
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.data_file.exists():
            self.data_file.write_text(self.seed_file.read_text(encoding="utf-8"), encoding="utf-8")

    def list_products(self) -> list[RetailProduct]:
        payload = json.loads(self.data_file.read_text(encoding="utf-8"))
        products = [RetailProduct.model_validate(item) for item in payload]
        return sorted(products, key=lambda item: (item.category, item.name.lower()))

    def list_products_response(self) -> ProductListResponse:
        items = self.list_products()
        return ProductListResponse(total=len(items), items=items)

    def get_product(self, product_id: str) -> RetailProduct | None:
        for product in self.list_products():
            if product.id == product_id:
                return product
        return None

    def create_product(self, payload: RetailProductCreate) -> RetailProduct:
        products = self.list_products()
        product = RetailProduct(id=str(uuid4()), **payload.model_dump())
        products.append(product)
        self._save_products(products)
        return product

    def update_product(self, product_id: str, payload: RetailProductUpdate) -> RetailProduct | None:
        products = self.list_products()
        for index, current_product in enumerate(products):
            if current_product.id == product_id:
                updated_product = RetailProduct(id=product_id, **payload.model_dump())
                products[index] = updated_product
                self._save_products(products)
                return updated_product
        return None

    def delete_product(self, product_id: str) -> bool:
        products = self.list_products()
        remaining_products = [product for product in products if product.id != product_id]
        if len(remaining_products) == len(products):
            return False
        self._save_products(remaining_products)
        return True

    def get_contracts(self) -> ContractsResponse:
        sample_products = self.list_products()[:3]
        sample_request = PackagingPreviewRequest(
            request_id="PKG-20260501-001",
            channel="direct_app",
            activity_code="SPRING_FAMILY",
            traveler_profile="family",
            selected_product_codes=[item.product_code for item in sample_products],
            fare_info=FareInfo(
                fare_id="FARE-001",
                origin="PVG",
                destination="CAN",
                cabin="economy",
                booking_class="Y",
                fare_family="value",
                base_fare=980,
                taxes=120,
                total_fare=1100,
                currency="CNY",
            ),
            od_service=ODServiceInfo(
                od_key="PVG-CAN-OW",
                trip_type="one_way",
                route_type="domestic",
                passenger_count=3,
                service_tags=["family", "weekend"],
            ),
            external_dependencies=ExternalDependencies(
                tag_dict={"family": "家庭出行", "premium": "高价值旅客"},
                channel_dict={"direct_app": "航司 APP", "direct_web": "航司官网"},
                activity_dict={"SPRING_FAMILY": "春季亲子活动"},
            ),
        )

        contracts = [
            ModuleContract(
                name="产品管理 -> 打包模型",
                source_module="新零售产品管理",
                target_module="新零售打包模型",
                description="产品管理模块输出产品与价格信息，供打包模型选择和组合。",
                fields=[
                    FieldDefinition(field="product_code", type="string", required=True, description="产品编码"),
                    FieldDefinition(field="name", type="string", required=True, description="产品名称"),
                    FieldDefinition(field="category", type="string", required=True, description="产品类型"),
                    FieldDefinition(field="sale_price", type="number", required=True, description="销售价"),
                    FieldDefinition(field="supported_channels", type="string[]", required=False, description="支持渠道"),
                    FieldDefinition(field="tags", type="string[]", required=False, description="标签"),
                ],
                sample_payload=[item.model_dump(mode="json") for item in sample_products],
            ),
            ModuleContract(
                name="产品&价格/运价/OD -> 打包模型",
                source_module="产品&价格信息 + 运价信息 + OD服务",
                target_module="新零售打包模型",
                description="打包模型输入载荷，定义模块通信的数据结构。",
                fields=[
                    FieldDefinition(field="request_id", type="string", required=True, description="请求唯一标识"),
                    FieldDefinition(field="channel", type="string", required=True, description="渠道编码"),
                    FieldDefinition(field="activity_code", type="string", required=True, description="活动编码"),
                    FieldDefinition(field="traveler_profile", type="string", required=True, description="旅客画像"),
                    FieldDefinition(field="selected_product_codes", type="string[]", required=False, description="指定参与打包的产品编码"),
                    FieldDefinition(field="fare_info", type="FareInfo", required=True, description="运价信息"),
                    FieldDefinition(field="od_service", type="ODServiceInfo", required=True, description="OD 服务输入"),
                    FieldDefinition(field="external_dependencies", type="ExternalDependencies", required=True, description="外部字典依赖"),
                ],
                sample_payload=sample_request.model_dump(mode="json"),
            ),
            ModuleContract(
                name="打包模型 -> View展示",
                source_module="新零售打包模型",
                target_module="View展示",
                description="打包模型输出展示卡片和组合结果。",
                fields=[
                    FieldDefinition(field="bundle_code", type="string", required=True, description="打包结果编码"),
                    FieldDefinition(field="bundle_name", type="string", required=True, description="打包名称"),
                    FieldDefinition(field="bundle_amount", type="number", required=True, description="打包价"),
                    FieldDefinition(field="labels", type="string[]", required=False, description="展示标签"),
                    FieldDefinition(field="components", type="BundleComponent[]", required=True, description="打包组件"),
                    FieldDefinition(field="view_display", type="ViewDisplayCard[]", required=True, description="展示卡片"),
                ],
                sample_payload={
                    "bundle_code": "BUNDLE-SPRING_FAMILY-001",
                    "bundle_name": "春季家庭出行礼包",
                    "bundle_amount": 1260,
                    "labels": ["家庭出行", "活动价"],
                    "components": [
                        {
                            "product_code": "SEAT_FAMILY",
                            "name": "家庭连坐",
                            "category": "seat",
                            "sale_price": 90,
                            "reason": "家庭旅客优先推荐连坐",
                        }
                    ],
                    "view_display": [
                        {
                            "title": "春季家庭出行礼包",
                            "subtitle": "机票 + 连坐 + 行李",
                            "badge_texts": ["家庭", "活动"],
                            "highlight_price": "CNY 1260",
                            "items": ["Value 票价", "家庭连坐", "20KG 行李"],
                        }
                    ],
                },
            ),
        ]

        return ContractsResponse(
            focus_modules=["新零售产品管理", "新零售打包模型"],
            note="当前版本仅实现图片中的蓝色重点模块，并给出模块间通信结构和样本数据。",
            contracts=contracts,
            sample_preview_request=sample_request,
        )

    def _save_products(self, products: list[RetailProduct]) -> None:
        serialized = [product.model_dump(mode="json") for product in products]
        self.data_file.write_text(json.dumps(serialized, ensure_ascii=False, indent=2), encoding="utf-8")
