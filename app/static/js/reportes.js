/**
 * Gráficas dinámicas del módulo de reportes (Chart.js).
 */
(function () {
    const payloadEl = document.getElementById("reportes-payload");
    const btnUltimoAno = document.getElementById("btn-ultimo-ano");
    if (btnUltimoAno) {
        btnUltimoAno.addEventListener("click", function () {
            const desde = btnUltimoAno.getAttribute("data-desde");
            const hasta = btnUltimoAno.getAttribute("data-hasta");
            const url = new URL(window.location.href);
            url.searchParams.set("desde", desde || "");
            url.searchParams.set("hasta", hasta || "");
            window.location.href = url.toString();
        });
    }

    if (typeof Chart === "undefined" || !payloadEl) {
        return;
    }

    let bundle;
    try {
        bundle = JSON.parse(payloadEl.textContent);
    } catch (e) {
        return;
    }

    const primary = "rgba(13, 110, 253, 0.85)";
    const primarySoft = "rgba(13, 110, 253, 0.2)";
    const palette = [
        "#0d6efd",
        "#6610f2",
        "#6f42c1",
        "#d63384",
        "#dc3545",
        "#fd7e14",
        "#198754",
        "#20c997",
        "#0dcaf0",
    ];

    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: true,
                position: "bottom",
            },
        },
    };

    new Chart(document.getElementById("chartEstados"), {
        type: "bar",
        data: {
            labels: bundle.estados.labels,
            datasets: [
                {
                    label: "Citas",
                    data: bundle.estados.values,
                    backgroundColor: primarySoft,
                    borderColor: primary,
                    borderWidth: 2,
                    borderRadius: 6,
                },
            ],
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: { display: false },
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 },
                },
            },
        },
    });

    new Chart(document.getElementById("chartEspecialidades"), {
        type: "doughnut",
        data: {
            labels: bundle.especialidades.labels,
            datasets: [
                {
                    data: bundle.especialidades.values,
                    backgroundColor: bundle.especialidades.labels.map(
                        (_, i) => palette[i % palette.length]
                    ),
                    borderWidth: 2,
                    borderColor: "#fff",
                },
            ],
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: {
                    display: true,
                    position: "bottom",
                },
            },
        },
    });

    const principalEl = document.getElementById("chartPrincipal");
    if (principalEl) {
        new Chart(principalEl, {
            type: "line",
            data: {
                labels: bundle.mensual.labels,
                datasets: [
                    {
                        label: "Reservas (citas) por mes",
                        data: bundle.mensual.values,
                        fill: true,
                        tension: 0.35,
                        borderColor: primary,
                        backgroundColor: primarySoft,
                        borderWidth: 3,
                        pointRadius: 5,
                        pointHoverRadius: 7,
                    },
                ],
            },
            options: {
                ...commonOptions,
                plugins: {
                    legend: { display: true, position: "top" },
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0 },
                    },
                },
            },
        });
    }

    const iaTextEl = document.getElementById("reporte-ia-text");
    const iaOutEl = document.getElementById("reporte-ia-analisis");
    if (iaTextEl && iaOutEl && typeof marked !== "undefined") {
        try {
            iaOutEl.innerHTML = marked.parse(JSON.parse(iaTextEl.textContent));
        } catch (e) {
            /* ignore */
        }
    }
})();
