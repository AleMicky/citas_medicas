/**
 * Gráficas comparativas — Reporte 2 (Tendencias y Comportamiento).
 */
(function () {
    const payloadEl = document.getElementById("reportes-payload");
    const btnPeriodo = document.getElementById("btn-ultimo-ano");
    if (btnPeriodo) {
        btnPeriodo.addEventListener("click", function () {
            const url = new URL(window.location.href);
            url.searchParams.set("desde", btnPeriodo.getAttribute("data-desde") || "");
            url.searchParams.set("hasta", btnPeriodo.getAttribute("data-hasta") || "");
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
    const primarySoft = "rgba(13, 110, 253, 0.25)";
    const secondary = "rgba(32, 201, 151, 0.85)";
    const secondarySoft = "rgba(32, 201, 151, 0.25)";
    const common = {
        responsive: true,
        maintainAspectRatio: false,
    };

    const cmp = document.getElementById("chartComparativa");
    if (cmp && bundle.comparativa) {
        new Chart(cmp, {
            type: "bar",
            data: {
                labels: bundle.comparativa.labels,
                datasets: [
                    {
                        label: "Reservas",
                        data: bundle.comparativa.values,
                        backgroundColor: [secondarySoft, primarySoft],
                        borderColor: [secondary, primary],
                        borderWidth: 2,
                        borderRadius: 8,
                    },
                ],
            },
            options: {
                ...common,
                plugins: { legend: { display: false } },
                scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
            },
        });
    }

    const mensual = document.getElementById("chartTendenciaMensual");
    if (mensual && bundle.mensual) {
        new Chart(mensual, {
            type: "line",
            data: {
                labels: bundle.mensual.labels,
                datasets: [
                    {
                        label: "Reservas por mes",
                        data: bundle.mensual.values,
                        borderColor: primary,
                        backgroundColor: primarySoft,
                        fill: true,
                        tension: 0.35,
                        borderWidth: 3,
                    },
                ],
            },
            options: {
                ...common,
                scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
            },
        });
    }

    const horas = document.getElementById("chartHoras");
    if (horas && bundle.horas) {
        new Chart(horas, {
            type: "bar",
            data: {
                labels: bundle.horas.labels,
                datasets: [
                    {
                        label: "Citas por hora",
                        data: bundle.horas.values,
                        backgroundColor: primarySoft,
                        borderColor: primary,
                        borderWidth: 1,
                    },
                ],
            },
            options: {
                ...common,
                plugins: { legend: { display: false } },
                scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
            },
        });
    }

    const pac = document.getElementById("chartPacientes");
    if (pac && bundle.pacientes) {
        new Chart(pac, {
            type: "bar",
            data: {
                labels: bundle.pacientes.labels,
                datasets: [
                    {
                        label: "Reservas",
                        data: bundle.pacientes.values,
                        backgroundColor: secondarySoft,
                        borderColor: secondary,
                        borderWidth: 2,
                        borderRadius: 6,
                    },
                ],
            },
            options: {
                ...common,
                indexAxis: "y",
                plugins: { legend: { display: false } },
                scales: { x: { beginAtZero: true, ticks: { precision: 0 } } },
            },
        });
    }

    const serv = document.getElementById("chartServiciosComparativo");
    if (serv && bundle.servicios_var) {
        new Chart(serv, {
            type: "bar",
            data: {
                labels: bundle.servicios_var.labels,
                datasets: [
                    {
                        label: "Período anterior",
                        data: bundle.servicios_var.anterior,
                        backgroundColor: secondarySoft,
                        borderColor: secondary,
                        borderWidth: 2,
                    },
                    {
                        label: "Período actual",
                        data: bundle.servicios_var.actual,
                        backgroundColor: primarySoft,
                        borderColor: primary,
                        borderWidth: 2,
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
