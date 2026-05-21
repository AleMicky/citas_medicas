"""Datos para Reporte 3: predicción, riesgos y recomendaciones inteligentes."""

from datetime import date, datetime, time, timedelta

from sqlalchemy import func

from app import db
from app.models.cita import Cita
from app.models.especialidad import Especialidad
from app.models.medico import Medico
from app.models.paciente import Paciente


def _add_month(ym: str) -> str:
    y, m = map(int, ym.split("-"))
    m += 1
    if m > 12:
        m, y = 1, y + 1
    return f"{y:04d}-{m:02d}"


class PredictionAnalyticsService:
    @staticmethod
    def build():
        ahora = datetime.now()
        hace_12 = ahora - timedelta(days=365)

        mes_expr = func.date_format(Cita.fecha, "%Y-%m")
        historico = (
            db.session.query(mes_expr, func.count(Cita.id))
            .filter(Cita.fecha >= hace_12)
            .group_by(mes_expr)
            .order_by(mes_expr)
            .all()
        )

        labels_hist = [m for m, _ in historico]
        values_hist = [c for _, c in historico]

        pronostico_labels = []
        pronostico_values = []
        metodo_pronostico = "media_móvil"

        if len(values_hist) >= 2:
            ventana = values_hist[-3:] if len(values_hist) >= 3 else values_hist
            base = sum(ventana) / len(ventana)
            if len(values_hist) >= 4:
                crecimiento = (values_hist[-1] - values_hist[-4]) / 3
            else:
                crecimiento = (values_hist[-1] - values_hist[0]) / max(
                    len(values_hist) - 1, 1
                )
            metodo_pronostico = "media_móvil_con_tendencia"
            ultimo_mes = labels_hist[-1] if labels_hist else date.today().strftime("%Y-%m")
            mes_cursor = ultimo_mes
            for _ in range(3):
                mes_cursor = _add_month(mes_cursor)
                pronostico_labels.append(mes_cursor)
                estimado = max(0, round(base + crecimiento * (len(pronostico_values) + 1)))
                pronostico_values.append(estimado)
        elif len(values_hist) == 1:
            mes_cursor = labels_hist[0]
            for _ in range(3):
                mes_cursor = _add_month(mes_cursor)
                pronostico_labels.append(mes_cursor)
                pronostico_values.append(values_hist[0])

        demanda_proyectada_3m = sum(pronostico_values)

        # Riesgos operativos
        citas_atrasadas = Cita.query.filter(
            Cita.fecha < ahora, Cita.estado == "Pendiente"
        ).count()
        citas_proximas = Cita.query.filter(
            Cita.fecha >= ahora,
            Cita.fecha <= ahora + timedelta(days=7),
            Cita.estado.in_(("Pendiente", "Confirmada")),
        ).count()
        total_citas = Cita.query.count() or 1
        pendientes = Cita.query.filter(Cita.estado == "Pendiente").count()
        pct_pendiente = round(pendientes / total_citas * 100, 1)

        medicos_sin_citas = (
            db.session.query(func.count(Medico.id))
            .outerjoin(Cita, Cita.medico_id == Medico.id)
            .filter(Cita.id.is_(None))
            .scalar()
        )

        riesgos = []
        if citas_atrasadas > 0:
            riesgos.append(
                {
                    "nivel": "alto",
                    "titulo": "Citas vencidas en estado Pendiente",
                    "detalle": f"{citas_atrasadas} cita(s) pasadas sin actualizar.",
                    "icono": "bi-exclamation-octagon",
                }
            )
        if pct_pendiente > 35:
            riesgos.append(
                {
                    "nivel": "medio",
                    "titulo": "Alto volumen de citas pendientes",
                    "detalle": f"{pct_pendiente} % del total están pendientes.",
                    "icono": "bi-exclamation-triangle",
                }
            )
        if medicos_sin_citas and medicos_sin_citas >= 2:
            riesgos.append(
                {
                    "nivel": "medio",
                    "titulo": "Capacidad médica subutilizada",
                    "detalle": f"{medicos_sin_citas} médico(s) sin citas registradas.",
                    "icono": "bi-person-x",
                }
            )
        if citas_proximas > 15:
            riesgos.append(
                {
                    "nivel": "bajo",
                    "titulo": "Agenda cargada próximos 7 días",
                    "detalle": f"{citas_proximas} citas pendientes o confirmadas.",
                    "icono": "bi-calendar-event",
                }
            )
        if not riesgos:
            riesgos.append(
                {
                    "nivel": "bajo",
                    "titulo": "Sin alertas críticas",
                    "detalle": "No se detectaron riesgos operativos graves.",
                    "icono": "bi-check-circle",
                }
            )

        # Clasificación automática de servicios (especialidades)
        q_esp = (
            db.session.query(
                Especialidad.nombre,
                func.count(Cita.id).label("cnt"),
            )
            .join(Medico, Medico.especialidad_id == Especialidad.id)
            .outerjoin(Cita, Cita.medico_id == Medico.id)
            .filter(Cita.fecha >= hace_12)
            .group_by(Especialidad.id, Especialidad.nombre)
            .all()
        )
        conteos = [c for _, c in q_esp]
        if conteos:
            ordenados = sorted(conteos)
            p67 = ordenados[int(len(ordenados) * 0.67)] if len(ordenados) > 1 else ordenados[-1]
            p33 = ordenados[int(len(ordenados) * 0.33)] if len(ordenados) > 1 else 0
        else:
            p67 = p33 = 0

        clasificacion = []
        for nombre, cnt in sorted(q_esp, key=lambda x: -x[1]):
            if cnt >= p67 and cnt > 0:
                clase = "Alta demanda"
                badge = "success"
            elif cnt <= p33:
                clase = "Baja demanda"
                badge = "secondary"
            else:
                clase = "Demanda media"
                badge = "primary"
            clasificacion.append(
                {
                    "servicio": nombre,
                    "citas_12m": cnt,
                    "clase": clase,
                    "badge": badge,
                }
            )

        # Recomendaciones de servicios (reglas)
        recomendaciones_reglas = []
        if clasificacion:
            top = clasificacion[0]
            recomendaciones_reglas.append(
                f"Priorizar agenda para «{top['servicio']}» ({top['clase'].lower()})."
            )
        bajas = [c for c in clasificacion if c["clase"] == "Baja demanda"]
        if bajas:
            recomendaciones_reglas.append(
                f"Promover especialidades con baja demanda: {', '.join(x['servicio'] for x in bajas[:3])}."
            )
        if pronostico_values and pronostico_values[0] > (values_hist[-1] if values_hist else 0):
            recomendaciones_reglas.append(
                "La proyección sugiere aumento de demanda: reforzar turnos en el próximo mes."
            )
        if citas_atrasadas:
            recomendaciones_reglas.append(
                "Confirmar o cancelar citas pendientes vencidas para limpiar la agenda."
            )

        return {
            "historico_mensual": [
                {"mes": m, "citas": c} for m, c in historico
            ],
            "pronostico": {
                "metodo": metodo_pronostico,
                "meses": pronostico_labels,
                "citas_estimadas": pronostico_values,
                "total_3_meses": demanda_proyectada_3m,
            },
            "riesgos": riesgos,
            "clasificacion_servicios": clasificacion,
            "recomendaciones_reglas": recomendaciones_reglas,
            "contexto": {
                "pacientes": Paciente.query.count(),
                "medicos": Medico.query.count(),
                "especialidades": Especialidad.query.count(),
                "citas_total": total_citas,
                "citas_proximas_7d": citas_proximas,
            },
            "charts": {
                "demanda": {
                    "labels_hist": labels_hist,
                    "values_hist": values_hist,
                    "labels_pred": pronostico_labels,
                    "values_pred": pronostico_values,
                },
                "clasificacion": {
                    "labels": [c["servicio"] for c in clasificacion[:8]],
                    "values": [c["citas_12m"] for c in clasificacion[:8]],
                    "colors": [
                        "#198754" if c["clase"] == "Alta demanda"
                        else "#6c757d" if c["clase"] == "Baja demanda"
                        else "#0d6efd"
                        for c in clasificacion[:8]
                    ],
                },
                "riesgos": {
                    "labels": ["Alto", "Medio", "Bajo"],
                    "values": [
                        sum(1 for r in riesgos if r["nivel"] == "alto"),
                        sum(1 for r in riesgos if r["nivel"] == "medio"),
                        sum(1 for r in riesgos if r["nivel"] == "bajo"),
                    ],
                },
            },
        }

    @staticmethod
    def to_llm_payload(data: dict) -> dict:
        return {
            "pronostico_demanda": data.get("pronostico"),
            "riesgos": data.get("riesgos"),
            "clasificacion": (data.get("clasificacion_servicios") or [])[:8],
            "recomendaciones_reglas": data.get("recomendaciones_reglas"),
            "contexto": data.get("contexto"),
            "ultimos_meses": (data.get("historico_mensual") or [])[-6:],
        }
