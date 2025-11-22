// Uses Chart.js (loaded in dashboard.html)

if (typeof Chart !== "undefined" && document.getElementById("stressChart")) {
    const ctx = document.getElementById("stressChart").getContext("2d");

    new Chart(ctx, {
        type: "line",
        data: {
            labels: chartLabels,
            datasets: [
                {
                    label: "Stress Index",
                    data: stressValues,
                    borderWidth: 2,
                    tension: 0.3,
                    fill: false
                },
                {
                    label: "Mental Load",
                    data: mentalValues,
                    borderWidth: 2,
                    borderDash: [5, 5],
                    tension: 0.3,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Time"
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: "Score"
                    }
                }
            }
        }
    });
}

