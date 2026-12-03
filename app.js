// Reads data/meter_latest.json and renders the needles and the weights table. No numbers are typed into the page.
fetch("data/meter_latest.json").then(r => r.json()).then(m => {
  document.getElementById("asof").textContent = "As of " + m.as_of_utc.replace("T", " ").replace("Z", " UTC") + ". Status: " + m.status.split(":")[0] + ".";
  const x = v => ((v + 100) / 200 * 100) + "%";
  const root = document.getElementById("scales");
  for (const [coin, d] of Object.entries(m.coins)) {
    const s = document.createElement("div");
    s.className = "scale";
    let h = '<span class="coin">' + coin + '</span><div class="rule"></div>';
    for (const t of [-100, -30, 0, 30, 100]) h += '<div class="tick" style="left:' + x(t) + '"></div>';
    for (const [k, v] of Object.entries(d.sub_scores)) {
      if (v === null) continue;
      h += '<div class="dot" style="left:' + x(v) + '" title="' + k + ' ' + v + '"></div>';
    }
    h += '<div class="needle" style="left:' + x(d.meter) + '"></div><div class="val" style="left:' + x(d.meter) + '">' + (d.meter > 0 ? "+" : "") + d.meter.toFixed(1) + '</div>';
    s.innerHTML = h;
    root.appendChild(s);
    const row = document.createElement("p");
    row.className = "small";
    row.style.margin = "0 8px 24px 56px";
    row.textContent = coin + ": " + d.label + ". " + Object.entries(d.sub_scores).map(([k, v]) => k + " " + (v === null ? "n/a" : (v > 0 ? "+" : "") + v)).join(", ") + ".";
    root.appendChild(row);
  }
  const from = {
    posts: "Lexicon score of a sample of X posts, weighted by reach and engagement, spam at zero",
    words: "Share of bullish-word posts among bull and bear word posts, last 6 hours against the week",
    news: "Lexicon score of headlines",
    funding: "Where the funding rate sits in its own week",
    price: "24 hour price move",
    herd: "Herd of Top Traders meter, verified wallets' positions",
  };
  const tb = document.querySelector("#weights tbody");
  for (const [k, w] of Object.entries(m.weights)) {
    tb.insertAdjacentHTML("beforeend", "<tr><td>" + k + '</td><td class="n">' + w.toFixed(2) + "</td><td>" + from[k] + "</td></tr>");
  }
});
fetch("reports/latest.html").then(r => r.text()).then(t => { document.getElementById("report").innerHTML = t; });
