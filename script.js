let chart;

function sendData() {
    const cpu = document.getElementById("cpu").value;
    const memory = document.getElementById("memory").value;
    const disk = document.getElementById("disk").value;
    const network = document.getElementById("network").value;

    fetch("/add", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            cpu: parseFloat(cpu),
            memory: parseFloat(memory),
            disk: parseFloat(disk),
            network: parseFloat(network)
        })
    })
    .then(response => response.json())
    .then(result => {
        if (result.status === "error") {
            alert("Error: " + result.message);
            return;
        }
        // Accessing result.data because the server wraps it
        document.getElementById("prediction").innerText = result.data.prediction;
        document.getElementById("risk").innerText = result.data.risk;
        updateChart(cpu, memory, disk, network);
    });
}

function updateChart(cpu, memory, disk, network) {
    const ctx = document.getElementById('chart').getContext('2d');

    if (chart) {
        chart.destroy();
    }

    chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['CPU', 'Memory', 'Disk', 'Network'],
            datasets: [{
                label: 'System Usage (%)',
                data: [cpu, memory, disk, network],
                backgroundColor: ['#6366f1', '#a855f7', '#eab308', '#f97316'],
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: { beginAtZero: true, max: 100, grid: { color: '#334155' } },
                x: { grid: { display: false } }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}

function autoDetect(event) {
    const btn = event ? event.target : document.querySelector("button[onclick*='autoDetect']");
    const originalText = btn.innerText;
    btn.innerText = "Detecting...";
    btn.disabled = true;

    fetch("/auto")
    .then(response => response.json())
    .then(result => {
        if (result.status === "error") {
            alert("Error: " + result.message);
        } else {
            // Accessing result.data because the server wraps it
            const d = result.data;
            document.getElementById("cpu").value = d.cpu;
            document.getElementById("memory").value = d.memory;
            document.getElementById("disk").value = d.disk;
            document.getElementById("network").value = d.network;

            document.getElementById("prediction").innerText = d.prediction;
            document.getElementById("risk").innerText = d.risk;

            updateChart(d.cpu, d.memory, d.disk, d.network);
        }
    })
    .catch(err => alert("Connection error: " + err))
    .finally(() => {
        btn.innerText = originalText;
        btn.disabled = false;
    });
}