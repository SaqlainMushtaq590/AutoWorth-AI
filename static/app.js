"use strict";
const $ = (id) => document.getElementById(id),
  models = [
    "Alto",
    "Civic",
    "City IVTEC",
    "Corolla GLI",
    "Cultus VXR",
    "Mehran VXR",
  ],
  names = {
    Alto: "Suzuki Alto",
    Civic: "Honda Civic",
    "City IVTEC": "Honda City IVTEC",
    "Corolla GLI": "Toyota Corolla GLI",
    "Cultus VXR": "Suzuki Cultus VXR",
    "Mehran VXR": "Suzuki Mehran VXR",
  },
  files = ["alto", "civic", "city", "corolla", "cultus", "mehran"];
const money = (n) => "PKR " + Math.round(n).toLocaleString("en-PK"),
  lak = (n) => Number(n).toFixed(2) + " lakh";
const read = (k, d) => {
    try {
      return JSON.parse(localStorage.getItem(k)) ?? d;
    } catch {
      return d;
    }
  },
  write = (k, v) => {
    try {
      localStorage.setItem(k, JSON.stringify(v));
      return true;
    } catch {
      return false;
    }
  };
function el(tag, text, cls) {
  const e = document.createElement(tag);
  if (text != null) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
async function request(path, data, signal) {
  const res = await fetch(path, {
    signal,
    ...(data
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data),
        }
      : {}),
  });
  if (!res.ok)
    throw Error(
      "Request failed (" + res.status + "). Please check the inputs or retry.",
    );
  return res.json();
}
function photo(img, fallback, model) {
  img.hidden = true;
  fallback.hidden = false;
  img.onload = () => {
    img.hidden = false;
    fallback.hidden = true;
  };
  img.onerror = () => {
    img.hidden = true;
    fallback.hidden = false;
  };
  img.alt = names[model] + " representative illustration";
  img.src = "/static/assets/" + files[models.indexOf(model)] + ".jpg";
}
function controls(id, initial, onChange) {
  const host = $(id),
    inputs = {};
  for (const [key, label, options, min, max, step] of [
    ["model", "Car model", models],
    ["fuel", "Fuel type", ["Petrol", "CNG"]],
    ["year", "Manufacturing year", null, 2005, 2018, 1],
    ["mileage", "Mileage (km)", null, 1000, 300000, 1000],
  ]) {
    let box = el("div", null, "control"),
      lab = el("label", label),
      input = el(options ? "select" : "input");
    input.id = id + "-" + key;
    lab.htmlFor = input.id;
    if (options) {
      for (const opt of options) {
        const o = el("option", key === "model" ? names[opt] : opt);
        o.value = opt;
        input.append(o);
      }
    } else {
      input.type = "range";
      input.min = min;
      input.max = max;
      input.step = step;
      let out = el("span");
      lab.append(out);
      const update = () =>
        (out.textContent = Number(input.value).toLocaleString("en-PK", {
          useGrouping: key === "mileage",
        }));
      input.addEventListener("input", update);
      input.value = initial[key];
      update();
    }
    input.value = initial[key];
    input.addEventListener("input", onChange);
    inputs[key] = input;
    box.append(lab, input);
    host.append(box);
  }
  return () => ({
    model: inputs.model.value,
    fuel: inputs.fuel.value,
    year: Number(inputs.year.value),
    mileage: Number(inputs.mileage.value),
  });
}
let seq = 0,
  timer,
  last = null,
  abort,
  compSeq = 0,
  trendSeq = 0,
  history = read("autoworth-history", []);
if (!Array.isArray(history)) history = [];
const base = { model: "Civic", year: 2016, mileage: 60000, fuel: "Petrol" };
const mainInput = controls("primary-controls", base, () => {
  seq++;
  if (abort) abort.abort();
  clearTimeout(timer);
  last = null;
  $("save").disabled = true;
  $("amount").textContent = "—";
  $("lakh").textContent = "";
  $("breakdown").replaceChildren();
  $("status").textContent = "Updating…";
  const c = mainInput();
  if (c.model !== photoModel) {
    photoModel = c.model;
    photo($("main-photo"), $("main-fallback"), c.model);
  }
  trendSeq++;
  $("trend").replaceChildren();
  timer = setTimeout(predict, 200);
});
let photoModel = base.model;
function bars(target, items) {
  const root = $(target);
  root.replaceChildren();
  const max = Math.max(0.001, ...items.map((x) => Math.abs(x[1])));
  for (const [label, v] of items) {
    const row = el("div"),
      head = el("div", null, "bar-label");
    head.append(el("span", label), el("strong", lak(v)));
    const track = el("div", null, "track"),
      fill = el("div", null, "fill" + (v < 0 ? " neg" : ""));
    fill.style.width = (Math.abs(v) / max) * 100 + "%";
    track.append(fill);
    row.append(head, track);
    root.append(row);
  }
}
async function predict() {
  const n = ++seq;
  abort = new AbortController();
  $("status").textContent = "Calculating…";
  $("save").disabled = true;
  try {
    const r = await request("/predict", mainInput(), abort.signal);
    if (n !== seq) return;
    last = r.usable ? r : null;
    $("amount").textContent = r.usable ? money(r.predicted_pkr) : "Unavailable";
    $("lakh").textContent = r.usable ? lak(r.predicted_lakh) : "";
    $("error").textContent =
      "Average historical prediction error: " +
      money(r.average_error_lakh * 100000) +
      ". Actual errors may be larger.";
    $("status").textContent =
      r.warning || "Historical estimate · not a current sale price.";
    bars(
      "breakdown",
      r.breakdown.map((p) => [p.component, p.contribution_lakh]),
    );
    $("save").disabled = !r.usable;
  } catch (e) {
    if (n !== seq || e.name === "AbortError") return;
    $("status").textContent = e.message;
    $("amount").textContent = "Unavailable";
    last = null;
  }
}
function invalidateCompare() {
  compSeq++;
  $("a-result").textContent = "—";
  $("b-result").textContent = "—";
  $("difference").textContent = "Inputs changed. Compare again.";
  $("compare-bars").replaceChildren();
  $("compare-button").disabled = false;
}
const aInput = controls("a-controls", base, invalidateCompare),
  bInput = controls(
    "b-controls",
    { ...base, model: "Corolla GLI", year: 2012, mileage: 90000 },
    invalidateCompare,
  );
$("compare-button").onclick = async () => {
  const n = ++compSeq;
  $("compare-button").disabled = true;
  $("difference").textContent = "Comparing…";
  try {
    const r = await request("/compare", { car_a: aInput(), car_b: bInput() });
    if (n !== compSeq) return;
    for (const [id, c] of [
      ["a-result", r.car_a],
      ["b-result", r.car_b],
    ])
      $(id).textContent = c.usable ? money(c.predicted_pkr) : "Unavailable";
    $("difference").textContent =
      r.higher === "equal"
        ? "Both estimates are equal."
        : r.higher
          ? "Car " +
            (r.higher === "car_a" ? "A" : "B") +
            " is higher by " +
            lak(r.difference_lakh) +
            "."
          : "One or both inputs are outside the supported estimate range.";
    bars(
      "compare-bars",
      [
        ["Car A", r.car_a.predicted_lakh],
        ["Car B", r.car_b.predicted_lakh],
      ].filter((x) => x[1] !== null),
    );
  } catch (e) {
    if (n === compSeq) $("difference").textContent = e.message;
  } finally {
    if (n === compSeq) $("compare-button").disabled = false;
  }
};
$("trend-button").onclick = async () => {
  const n = ++trendSeq,
    car = mainInput();
  $("trend").textContent = "Calculating…";
  try {
    const results = await Promise.all(
      [10000, 50000, 100000, 150000, 200000, 250000, 300000].map((mileage) =>
        request("/predict", { ...car, mileage }),
      ),
    );
    if (n !== trendSeq) return;
    bars(
      "trend",
      results
        .filter((x) => x.usable)
        .map((x) => [x.car.mileage.toLocaleString() + " km", x.predicted_lakh]),
    );
    if (!$("trend").children.length)
      $("trend").textContent = "No supported estimates for these inputs.";
  } catch (e) {
    if (n === trendSeq) $("trend").textContent = e.message;
  }
};
function renderHistory() {
  const root = $("history-list");
  root.replaceChildren();
  if (!history.length)
    root.append(el("p", "No valuations saved yet.", "muted"));
  for (const item of history) {
    if (!item || !item.car || !Number.isFinite(item.predicted_pkr)) continue;
    const row = el("div", null, "history-row"),
      c = item.car;
    row.append(
      el(
        "span",
        `${names[c.model] || c.model} · ${c.year} · ${Number(c.mileage).toLocaleString()} km · ${c.fuel}`,
      ),
      el("strong", money(item.predicted_pkr)),
    );
    root.append(row);
  }
}
$("save").onclick = () => {
  if (!last) return;
  history.unshift({
    car: last.car,
    predicted_pkr: last.predicted_pkr,
    time: new Date().toISOString(),
  });
  history = history.slice(0, 50);
  const saved = write("autoworth-history", history);
  renderHistory();
  $("status").textContent = saved
    ? "Valuation saved in this browser."
    : "Saved temporarily; browser storage is unavailable.";
};
$("clear").onclick = () => {
  history = [];
  write("autoworth-history", history);
  renderHistory();
};
$("export").onclick = () => {
  if (!history.length) return;
  const rows = [
    ["Time", "Model", "Year", "Mileage", "Fuel", "PKR"],
    ...history.map((x) => [
      x.time,
      x.car.model,
      x.car.year,
      x.car.mileage,
      x.car.fuel,
      x.predicted_pkr,
    ]),
  ];
  const csv = rows
    .map((r) =>
      r.map((v) => '"' + String(v).replaceAll('"', '""') + '"').join(","),
    )
    .join("\n");
  const u = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  const a = el("a");
  a.href = u;
  a.download = "valuations.csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 1000);
};
function theme(light) {
  document.body.classList.toggle("light", light);
  $("theme").textContent = light ? "Dark mode" : "Light mode";
  write("autoworth-light", light);
}
theme(read("autoworth-light", false));
$("theme").onclick = () => theme(!document.body.classList.contains("light"));
let slide = 1,
  paused = matchMedia("(prefers-reduced-motion: reduce)").matches;
function hero() {
  const model = models[slide];
  $("hero-name").textContent = names[model];
  photo($("hero-photo"), $("hero-fallback"), model);
  [...$("dots").children].forEach((x, i) => {
    x.classList.toggle("active", i === slide);
    x.setAttribute("aria-pressed", String(i === slide));
  });
}
models.forEach((m, i) => {
  const b = el("button", null, "dot");
  b.setAttribute("aria-label", names[m]);
  b.onclick = () => {
    slide = i;
    hero();
  };
  $("dots").append(b);
});
$("pause").textContent = paused ? "Play" : "Pause";
$("pause").onclick = () => {
  paused = !paused;
  $("pause").textContent = paused ? "Play" : "Pause";
};
hero();
setInterval(() => {
  if (!paused) {
    slide = (slide + 1) % models.length;
    hero();
  }
}, 5000);
photo($("main-photo"), $("main-fallback"), base.model);
renderHistory();
predict();
request("/metadata")
  .then((d) => {
    const m = d.metrics;
    for (const [k, v] of [
      ["R² (test)", m.test_r2.toFixed(4)],
      ["Mean absolute error", lak(m.test_mae)],
      ["RMSE", lak(m.test_rmse)],
      ["Test listings", m.test_rows],
    ]) {
      const card = el("div", null, "metric");
      card.append(el("span", k), el("strong", v));
      $("metrics").append(card);
    }
  })
  .catch(() => {
    $("metrics").textContent = "Performance data unavailable.";
  });
