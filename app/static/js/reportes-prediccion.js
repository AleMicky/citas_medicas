/**
 * Gráficas — Reporte 3 (Predicción y recomendación inteligente).
 */
(function () {
    const payloadEl = document.getElementById("reportes-payload");
    if (typeof Chart === "undefined" || !payloadEl) {
        return;
    }

    let bundle;
    try {
        bundle = JSON.parse(payloadEl.textContent);
    } catch (e) {
        return;
    }

    const primary = "rgba(13, 110, 253, 0.9)";
    const primarySoft = "rgba(13, 110, 253, 0.15)";
    const predColor = "rgba(255, 193, 7, 0.9)";
    const predSoft = "rgba(255, 193, 7, 0.2)";
    const common = { responsive: true, maintainAspectRatio: false };

    const demanda = document.getElementById("chartDemanda");
    if (demanda && bundle.demanda) {
        const d = bundle.demanda;
        const allLabels = d.labels_hist.concat(d.labels_pred);
        const histData = d.values_hist.concat(
            Array(d.labels_pred.length).fill(null)
        );
        const predData = Array(d.labels_hist.length)
            .fill(null)
            .concat(d.values_pred);

        new Chart(demanda, {
            type: "line",
            data: {
                labels: allLabels,
                datasets: [
                    {
                        label: "Histórico",
                        data: histData,
                        borderColor: primary,
                        backgroundColor: primarySoft,
                        fill: true,
                        tension: 0.3,
                        borderWidth: 2,
                        spanGaps: false,
                    },
                    {
                        label: "Proyección",
                        data: predData,
                        borderColor: predColor,
                        backgroundColor: predSoft,
                        borderDash: [8, 4],
                        fill: false,
                        tension: 0.3,
                        borderWidth: 2,
                        pointStyle: "rectRot",
                    },
                ],
            },
            options: {
                ...common,
                plugins: { legend: { position: "top" } },
                scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
            },
        });
    }

    const clasif = document.getElementById("chartClasificacion");
    if (clasif && bundle.clasificacion && bundle.clasificacion.labels.length) {
        new Chart(clasif, {
            type: "doughnut",
            data: {
                labels: bundle.clasificacion.labels,
                datasets: [
                    {
                        data: bundle.clasificacion.values,
                        backgroundColor: bundle.clasificacion.colors,
                        borderWidth: 2,
                        borderColor: "#fff",
                    },
                ],
            },
            options: {
                ...common,
                plugins: { legend: { position: "bottom" } },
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
