const productsList = document.getElementById("products-list");
const contractsList = document.getElementById("contracts-list");
const refreshButton = document.getElementById("refresh-button");
const previewForm = document.getElementById("preview-form");
const bundlesList = document.getElementById("bundles-list");
const viewList = document.getElementById("view-list");
const traceOutput = document.getElementById("trace-output");
const createForm = document.getElementById("create-form");
const productJson = document.getElementById("product-json");
const createStatus = document.getElementById("create-status");

function createListItem(text) {
  const item = document.createElement("li");
  item.textContent = text;
  return item;
}

function renderProducts(items) {
  productsList.innerHTML = "";
  items.forEach((product) => {
    const card = document.createElement("article");
    card.className = "rule-card";
    card.innerHTML = `
      <div class="rule-card-header">
        <div>
          <h3>${product.name}</h3>
          <p>${product.description || "无描述"}</p>
        </div>
      </div>
      <div class="chip-row">
        <span class="chip">编码: ${product.product_code}</span>
        <span class="chip">类型: ${product.category}</span>
        <span class="chip">价格: ${product.sale_price} ${product.currency}</span>
        <span class="chip">${product.enabled ? "启用" : "停用"}</span>
      </div>
      <div class="rule-columns">
        <div>
          <strong>支持渠道</strong>
          <ul>${(product.supported_channels || []).map((item) => `<li>${item}</li>`).join("")}</ul>
        </div>
        <div>
          <strong>标签</strong>
          <ul>${(product.tags || []).map((item) => `<li>${item}</li>`).join("")}</ul>
        </div>
      </div>
    `;
    productsList.appendChild(card);
  });
}

function renderContracts(contracts) {
  contractsList.innerHTML = "";
  contracts.forEach((contract) => {
    const card = document.createElement("article");
    card.className = "rule-card";
    card.innerHTML = `
      <h3>${contract.name}</h3>
      <p>${contract.description}</p>
      <div class="chip-row">
        <span class="chip">${contract.source_module}</span>
        <span class="chip">-></span>
        <span class="chip">${contract.target_module}</span>
      </div>
      <div class="rule-columns">
        <div>
          <strong>字段定义</strong>
          <ul>
            ${contract.fields
              .map(
                (field) =>
                  `<li>${field.field} (${field.type}) ${field.required ? "[必填]" : "[可选]"} - ${field.description}</li>`
              )
              .join("")}
          </ul>
        </div>
        <div>
          <strong>样本数据</strong>
          <pre class="trace">${JSON.stringify(contract.sample_payload, null, 2)}</pre>
        </div>
      </div>
    `;
    contractsList.appendChild(card);
  });
}

async function loadProducts() {
  const response = await fetch("/api/products");
  const payload = await response.json();
  renderProducts(payload.items);
}

async function loadContracts() {
  const response = await fetch("/api/contracts");
  const payload = await response.json();
  renderContracts(payload.contracts);
}

function formToPayload(formData) {
  const baseFare = Number(formData.get("base_fare"));
  const taxes = Number(formData.get("taxes"));
  const totalFare = Number(formData.get("total_fare"));
  const serviceTags = String(formData.get("service_tags") || "")
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);

  return {
    request_id: String(formData.get("request_id") || "preview-ui-001"),
    channel: formData.get("channel"),
    activity_code: formData.get("activity_code"),
    traveler_profile: formData.get("traveler_profile"),
    fare_info: {
      fare_id: "FARE-DEMO-001",
      origin: formData.get("origin"),
      destination: formData.get("destination"),
      cabin: formData.get("cabin"),
      booking_class: "Y",
      fare_family: formData.get("fare_family"),
      base_fare: baseFare,
      taxes: taxes,
      total_fare: totalFare || baseFare + taxes,
      currency: "CNY",
    },
    od_service: {
      od_key: `${formData.get("origin")}-${formData.get("destination")}`,
      trip_type: "OW",
      route_type: "domestic",
      passenger_count: 1,
      service_tags: serviceTags,
    },
    external_dependencies: {
      tag_dict: {
        family: "家庭出行",
        business: "商务出行",
        weekend: "周末出行",
        leisure: "休闲出行",
      },
      channel_dict: {
        direct_app: "直销 App",
        direct_web: "官网",
      },
      activity_dict: {
        summer_bundle: "暑运组合活动",
        family_special: "家庭特惠活动",
      },
    },
  };
}

previewForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = formToPayload(new FormData(previewForm));
  const response = await fetch("/api/packaging/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const result = await response.json();

  bundlesList.innerHTML = "";
  viewList.innerHTML = "";
  traceOutput.textContent = result.trace.join("\n");

  if (!result.bundles.length) {
    bundlesList.appendChild(createListItem("当前没有可输出的打包结果"));
  } else {
    result.bundles.forEach((bundle) => {
      bundlesList.appendChild(
        createListItem(
          `${bundle.bundle_name} (${bundle.bundle_code}) - 原价 ${bundle.original_amount} / 打包价 ${bundle.bundle_amount}`
        )
      );
    });
  }

  if (!result.view_display.length) {
    viewList.appendChild(createListItem("当前没有生成 View 展示卡片"));
  } else {
    result.view_display.forEach((card) => {
      viewList.appendChild(
        createListItem(`${card.title} | ${card.subtitle} | ${card.highlight_price}`)
      );
    });
  }
});

createForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  createStatus.textContent = "";
  try {
    const payload = JSON.parse(productJson.value);
    const response = await fetch("/api/products", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "新增失败");
    }
    createStatus.textContent = "产品已新增";
    await loadProducts();
  } catch (error) {
    createStatus.textContent = `新增失败: ${error.message}`;
  }
});

refreshButton.addEventListener("click", async () => {
  await loadProducts();
  await loadContracts();
});

loadProducts();
loadContracts();
