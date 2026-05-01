const rulesList = document.getElementById("rules-list");
const refreshButton = document.getElementById("refresh-button");
const simulationForm = document.getElementById("simulation-form");
const matchedRules = document.getElementById("matched-rules");
const offerActions = document.getElementById("offer-actions");
const traceOutput = document.getElementById("trace-output");
const createForm = document.getElementById("create-form");
const ruleJson = document.getElementById("rule-json");
const createStatus = document.getElementById("create-status");

function createListItem(text) {
  const item = document.createElement("li");
  item.textContent = text;
  return item;
}

function renderRules(items) {
  rulesList.innerHTML = "";
  items.forEach((rule) => {
    const card = document.createElement("article");
    card.className = "rule-card";

    const tags = [
      `场景: ${rule.scene}`,
      `优先级: ${rule.priority}`,
      rule.enabled ? "启用" : "停用",
    ]
      .map((tag) => `<span class="chip">${tag}</span>`)
      .join("");

    const actions = rule.actions
      .map((action) => `<li>${action.label} (${action.type}): ${JSON.stringify(action.value)}</li>`)
      .join("");

    const conditions = rule.condition_group.conditions
      .map(
        (condition) =>
          `<li>${condition.field} ${condition.operator} ${JSON.stringify(condition.value)}</li>`
      )
      .join("");

    card.innerHTML = `
      <div class="rule-card-header">
        <div>
          <h3>${rule.name}</h3>
          <p>${rule.description || "无描述"}</p>
        </div>
        <button class="danger" data-rule-id="${rule.id}">删除</button>
      </div>
      <div class="chip-row">${tags}</div>
      <div class="rule-columns">
        <div>
          <strong>条件 (${rule.condition_group.logic})</strong>
          <ul>${conditions}</ul>
        </div>
        <div>
          <strong>动作</strong>
          <ul>${actions}</ul>
        </div>
      </div>
    `;

    rulesList.appendChild(card);
  });

  Array.from(document.querySelectorAll("[data-rule-id]")).forEach((button) => {
    button.addEventListener("click", async () => {
      const ruleId = button.getAttribute("data-rule-id");
      await fetch(`/api/rules/${ruleId}`, { method: "DELETE" });
      await loadRules();
    });
  });
}

async function loadRules() {
  const response = await fetch("/api/rules");
  const payload = await response.json();
  renderRules(payload.items);
}

function formToPayload(formData) {
  return {
    channel: formData.get("channel"),
    market: formData.get("market"),
    origin: formData.get("origin"),
    destination: formData.get("destination"),
    trip_type: formData.get("trip_type"),
    cabin: formData.get("cabin"),
    fare_family: formData.get("fare_family"),
    member_tier: formData.get("member_tier"),
    booking_days_before_departure: Number(formData.get("booking_days_before_departure")),
    passenger_type: formData.get("passenger_type"),
    passenger_count: Number(formData.get("passenger_count")),
    basket_total: Number(formData.get("basket_total")),
    currency: formData.get("currency"),
    route_group: formData.get("route_group"),
    corporate_account: formData.get("corporate_account") === "true",
    itinerary_tags: String(formData.get("itinerary_tags") || "")
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean),
  };
}

simulationForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = formToPayload(new FormData(simulationForm));
  const response = await fetch("/api/evaluate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const result = await response.json();

  matchedRules.innerHTML = "";
  offerActions.innerHTML = "";
  traceOutput.textContent = result.trace.join("\n");

  if (!result.matched_rules.length) {
    matchedRules.appendChild(createListItem("没有命中规则"));
  } else {
    result.matched_rules.forEach((rule) => {
      matchedRules.appendChild(createListItem(`${rule.name} (#${rule.id})`));
    });
  }

  if (!result.actions.length) {
    offerActions.appendChild(createListItem("没有输出 offer"));
  } else {
    result.actions.forEach((action) => {
      offerActions.appendChild(
        createListItem(`${action.label} [${action.type}] -> ${JSON.stringify(action.value)}`)
      );
    });
  }
});

createForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  createStatus.textContent = "";
  try {
    const payload = JSON.parse(ruleJson.value);
    const response = await fetch("/api/rules", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "新增失败");
    }

    createStatus.textContent = "规则已新增";
    await loadRules();
  } catch (error) {
    createStatus.textContent = `新增失败: ${error.message}`;
  }
});

refreshButton.addEventListener("click", loadRules);
loadRules();
