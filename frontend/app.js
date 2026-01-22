const API_URL = "http://127.0.0.1:8000/predict/latest";

async function loadPrediction() {
  try {
    const res = await fetch(API_URL);
    const data = await res.json();

    const prob = (data.probability * 100).toFixed(2);
    const bias = data.bias;

    // Update probability
    document.getElementById("probability").innerText = `${prob}%`;

    // Update bias badge
    const badge = document.getElementById("biasBadge");
    badge.innerText = bias;

    badge.classList.remove("bg-bullish", "bg-bearish", "bg-neutral");

    if (bias === "Bullish") badge.classList.add("bg-bullish");
    if (bias === "Bearish") badge.classList.add("bg-bearish");
    if (bias === "Neutral") badge.classList.add("bg-neutral");

    // Update timestamp
    document.getElementById("lastUpdated").innerText =
      new Date(data.created_at).toLocaleString();

  } catch (err) {
    console.error("Failed to load prediction", err);
  }
}

loadPrediction();
