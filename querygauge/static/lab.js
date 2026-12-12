const byId = (id) => document.getElementById(id);
const form = byId("request");
const limitInput = byId("limit");
const offsetInput = byId("offset");
const run = form.querySelector("button");
const previous = byId("previous");
const next = byId("next");
const error = byId("error");
const loading = byId("loading");
let page = null;

function render(data, limit, offset, params) {
  const { baseline_statements: baseline, optimized_statements: optimized, budget, tickets } = data;
  const saved = baseline - optimized;
  const withinBudget = optimized <= budget;
  const scale = Math.max(4, Math.ceil(Math.max(baseline, optimized) / 4));
  ["one", "two", "three", "four"].forEach((name, index) => {
    byId("tick-" + name).textContent = scale * (index + 1);
  });
  for (const [name, count] of [["baseline", baseline], ["optimized", optimized]]) {
    byId(name + "-count").textContent = count;
    byId(name + "-bar").style.setProperty("--value", count / (scale * 4));
  }
  const percent = baseline ? Math.round(100 * saved / baseline) : 0;
  byId("reduction").textContent = percent + "%";
  byId("saved").textContent = saved + (saved === 1 ? " fewer SQL statement" : " fewer SQL statements");
  byId("budget-state").textContent = withinBudget ? "Within budget" : "Over budget";
  byId("budget-state").classList.toggle("warning", !withinBudget);
  byId("budget-detail").textContent = optimized + " / " + budget + " statements";

  const rows = tickets.map((ticket) => {
    const row = document.createElement("tr");
    for (const value of ["#" + ticket.id, ticket.subject, ticket.latest_comment?.body ?? "No comments"]) {
      row.insertCell().textContent = value;
    }
    return row;
  });
  if (!rows.length) {
    const row = document.createElement("tr");
    const cell = row.insertCell();
    cell.colSpan = 3;
    cell.className = "empty";
    cell.textContent = "No tickets at this offset.";
    rows.push(row);
  }
  byId("tickets").replaceChildren(...rows);
  document.querySelector(".table-scroll").scrollTop = 0;
  const summary = tickets.length + (tickets.length === 1 ? " ticket returned" : " tickets returned");
  byId("result-summary").textContent = summary + " · Limit " + limit + " · Offset " + offset;
  byId("api-link").href = "/tickets?" + params;
  const url = new URL(window.location.href);
  url.search = params.toString();
  history.replaceState(null, "", url);
  byId("page-offset").textContent = "Offset " + offset;
  loading.textContent = summary + ". " + optimized + " optimized SQL statements.";
  page = { limit, offset, size: tickets.length };
}

function updateControls(busy) {
  run.disabled = busy;
  previous.disabled = busy || !page || page.offset === 0;
  next.disabled = busy || !page || page.size < page.limit;
}

async function benchmark() {
  if (run.disabled || !form.reportValidity()) return;
  error.hidden = true;
  loading.textContent = "Running benchmark.";
  updateControls(true);
  const limit = limitInput.valueAsNumber;
  const offset = offsetInput.valueAsNumber;
  const params = new URLSearchParams({ limit, offset });
  try {
    const response = await fetch("/lab/benchmark?" + params, { cache: "no-store", signal: AbortSignal.timeout(15000) });
    if (!response.ok) throw new Error("Benchmark failed with status " + response.status);
    render(await response.json(), limit, offset, params);
  } catch {
    error.textContent = "Could not run the benchmark. Check the API connection and try again.";
    error.hidden = false;
    loading.textContent = "";
    if (!page) {
      byId("result-summary").textContent = "No results yet";
      byId("tickets").querySelector("td").textContent = "Run the benchmark to load ticket data.";
    }
  } finally {
    updateControls(false);
  }
}

function navigate(direction) {
  limitInput.value = page.limit;
  offsetInput.value = Math.max(0, page.offset + direction * page.limit);
  benchmark();
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  benchmark();
});
previous.addEventListener("click", () => navigate(-1));
next.addEventListener("click", () => navigate(1));

const incoming = new URLSearchParams(window.location.search);
for (const input of [limitInput, offsetInput]) {
  const value = incoming.get(input.name);
  if (value !== null && /^\d+$/.test(value)) {
    input.value = value;
    if (!input.validity.valid) input.value = input.defaultValue;
  }
}
benchmark();
