// ----------------------------
// INITIAL DUMMY DATA
// ----------------------------
let dates = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"];
let cumulativeReturns = [5, 12, 18, 35, 42, 55];
let realPrices = [42000, 46000, 48000, 45000, 52000, 50000];
let predictedPrices = [43000, 47000, 46000, 48000, 54000, 52000];

// ----------------------------
// CUMULATIVE RETURN CHART
// ----------------------------
const cumulativeChart = new Chart(
  document.getElementById("cumulativeChart"),
  {
    type: "line",
    data: {
      labels: dates,
      datasets: [{
        label: "Return %",
        data: cumulativeReturns,
        borderColor: "#22d3ee",
        backgroundColor: "rgba(34,211,238,0.15)",
        fill: true,
        tension: 0.4
      }]
    },
    options: {
      plugins: { legend: { display: false }},
      scales: {
        x: { ticks: { color: "#94a3b8" }},
        y: { ticks: { color: "#94a3b8" }}
      }
    }
  }
);

// ----------------------------
// PREDICTED VS REAL CHART
// ----------------------------
const comparisonChart = new Chart(
  document.getElementById("comparisonChart"),
  {
    type: "line",
    data: {
      labels: dates,
      datasets: [
        {
          label: "Real BTC Price",
          data: realPrices,
          borderColor: "#38bdf8",
          tension: 0.4
        },
        {
          label: "Predicted BTC Price",
          data: predictedPrices,
          borderColor: "#fb923c",
          borderDash: [6, 6],
          tension: 0.4
        }
      ]
    },
    options: {
      scales: {
        x: { ticks: { color: "#94a3b8" }},
        y: { ticks: { color: "#94a3b8" }}
      }
    }
  }
);

// ----------------------------
// FETCH FROM BACKEND API
// ----------------------------
fetch("http://localhost:8000/api/predictions")
  .then(res => res.json())
  .then(data => {

    // Update cards
    document.getElementById("lastPrice").innerText =
      `$${data.last_prediction.toLocaleString()}`;

    document.getElementById("confidence").innerText =
      `${(data.confidence * 100).toFixed(2)}%`;

    document.getElementById("return24h").innerText =
      `+${data.return_24h.toFixed(2)}%`;

    // Update cumulative chart
    cumulativeChart.data.labels = data.dates;
    cumulativeChart.data.datasets[0].data = data.cumulative_returns;
    cumulativeChart.update();

    // Update comparison chart
    comparisonChart.data.labels = data.dates;
    comparisonChart.data.datasets[0].data = data.real_prices;
    comparisonChart.data.datasets[1].data = data.predicted_prices;
    comparisonChart.update();
  })
  .catch(err => {
    console.error("Failed to fetch ML data:", err);
  });
