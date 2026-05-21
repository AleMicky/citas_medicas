"""Análisis de tendencias y comportamiento para el Reporte 2."""

from datetime import date, datetime, time, timedelta

from sqlalchemy import func

from app import db
from app.models.cita import Cita
from app.models.especialidad import Especialidad
from app.models.medico import Medico
from app.models.paciente import Paciente


def _parse_date(value):
    raw = (value or "").strip()
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError:
        return None


def _bounds(desde_d, hasta_d):
    desde_dt = hasta_dt = None
    if desde_d:
        desde_dt = datetime.combine(desde_d, time.min)
    if hasta_d:
        hasta_dt = datetime.combine(hasta_d, time.max)
    return desde_dt, hasta_dt


def _filter_period(stmt, desde_dt, hasta_dt):
    if desde_dt is not None:
        stmt = stmt.filter(Cita.fecha >= desde_dt)
    if hasta_dt is not None:
        stmt = stmt.filter(Cita.fecha <= hasta_dt)
    return stmt


class TrendsAnalyticsService:
    @staticmethod
    def _resolve_periods(desde_str=None, hasta_str=None):
        hasta_d = _parse_date(hasta_str) or date.today()
        desde_d = _parse_date(desde_str) or (hasta_d - timedelta(days=180))
        if desde_d > hasta_d:
            desde_d, hasta_d = hasta_d, desde_d

        span_days = (hasta_d - desde_d).days + 1
        ant_hasta = desde_d - timedelta(days=1)
        ant_desde = ant_hasta - timedelta(days=span_days - 1)

        return {
            "actual": (desde_d, hasta_d, *_bounds(desde_d, hasta_d)),
            "anterior": (ant_desde, ant_hasta, *_bounds(ant_desde, ant_hasta)),
            "span_days": span_days,
        }

    @staticmethod
    def build(desde_str=None, hasta_str=None):
        periodos = TrendsAnalyticsService._resolve_periods(desde_str, hasta_str)
        act_desde_d, act_hasta_d, act_desde_dt, act_hasta_dt = (
            periodos["actual"][0],
            periodos["actual"][1],
            periodos["actual"][2],
            periodos["actual"][3],
        )
        ant_desde_d, ant_hasta_d, ant_desde_dt, ant_hasta_dt = (
            periodos["anterior"][0],
            periodos["anterior"][1],
            periodos["anterior"][2],
            periodos["anterior"][3],
        )

        citas_actual = (
            _filter_period(Cita.query, act_desde_dt, act_hasta_dt).count()
        )
        citas_anterior = (
            _filter_period(Cita.query, ant_desde_dt, ant_hasta_dt).count()
        )
        variacion_total = TrendsAnalyticsService._pct_change(
            citas_anterior, citas_actual
        )

        mes_expr = func.date_format(Cita.fecha, "%Y-%m")
        por_mes_actual = (
            _filter_period(
                db.session.query(mes_expr, func.count(Cita.id)).select_from(Cita),
                act_desde_dt,
                act_hasta_dt,
            )
            .group_by(mes_expr)
            .order_by(mes_expr)
            .all()
        )

        hora_expr = func.hour(Cita.fecha)
        por_hora = (
            _filter_period(
                db.session.query(hora_expr, func.count(Cita.id)).select_from(Cita),
                act_desde_dt,
                act_hasta_dt,
            )
            .group_by(hora_expr)
            .order_by(hora_expr)
            .all()
        )
        horas_map = {h: c for h, c in por_hora}
        labels_hora = [f"{h:02d}:00" for h in range(24)]
        values_hora = [horas_map.get(h, 0) for h in range(24)]
        hora_pico = max(range(24), key=lambda h: horas_map.get(h, 0)) if horas_map else None

        pacientes_frecuentes = (
            _filter_period(
                db.session.query(Paciente.nombre, func.count(Cita.id))
                .select_from(Cita)
                .join(Paciente, Cita.paciente_id == Paciente.id),
                act_desde_dt,
                act_hasta_dt,
            )
            .group_by(Paciente.id, Paciente.nombre)
            .order_by(func.count(Cita.id).desc())
            .limit(10)
            .all()
        )

        q_act_esp = (
            db.session.query(Especialidad.nombre, func.count(Cita.id))
            .select_from(Cita)
            .join(Medico, Cita.medico_id == Medico.id)
            .join(Especialidad, Medico.especialidad_id == Especialidad.id)
        )
        por_esp_actual = dict(
            _filter_period(q_act_esp, act_desde_dt, act_hasta_dt)
            .group_by(Especialidad.id, Especialidad.nombre)
            .all()
        )

        q_ant_esp = (
            db.session.query(Especialidad.nombre, func.count(Cita.id))
            .select_from(Cita)
            .join(Medico, Cita.medico_id == Medico.id)
            .join(Especialidad, Medico.especialidad_id == Especialidad.id)
        )
        por_esp_anterior = dict(
            _filter_period(q_ant_esp, ant_desde_dt, ant_hasta_dt)
            .group_by(Especialidad.id, Especialidad.nombre)
            .all()
        )

        todas_esp = set(por_esp_actual) | set(por_esp_anterior)
        servicios_variacion = []
        for nombre in sorted(todas_esp):
            ca = por_esp_actual.get(nombre, 0)
            cn = por_esp_anterior.get(nombre, 0)
            servicios_variacion.append(
                {
                    "servicio": nombre,
                    "periodo_actual": ca,
                    "periodo_anterior": cn,
                    "variacion_pct": TrendsAnalyticsService._pct_change(cn, ca),
                }
            )
        servicios_variacion.sort(
            key=lambda x: x["variacion_pct"] if x["variacion_pct"] is not None else -999,
            reverse=True,
        )

        return {
            "periodo_actual": {
                "desde": act_desde_d.isoformat(),
                "hasta": act_hasta_d.isoformat(),
            },
            "periodo_anterior": {
                "desde": ant_desde_d.isoformat(),
                "hasta": ant_hasta_d.isoformat(),
            },
            "comparativa_reservas": {
                "periodo_actual": citas_actual,
                "periodo_anterior": citas_anterior,
                "variacion_pct": variacion_total,
            },
            "tendencia_mensual": [
                {"mes": m, "citas": c} for m, c in por_mes_actual
            ],
            "horarios_actividad": {
                "hora_pico": hora_pico,
                "franjas": [
                    {"hora": labels_hora[i], "citas": values_hora[i]}
                    for i in range(24)
                    if values_hora[i] > 0
                ],
                "top_5_horas": sorted(
                    [
                        {"hora": f"{h:02d}:00", "citas": horas_map[h]}
                        for h in horas_map
                    ],
                    key=lambda x: x["citas"],
                    reverse=True,
                )[:5],
            },
            "clientes_frecuentes": [
                {"paciente": n, "reservas": c} for n, c in pacientes_frecuentes
            ],
            "servicios_crecimiento": servicios_variacion[:8],
            "servicios_disminucion": sorted(
                [s for s in servicios_variacion if (s["variacion_pct"] or 0) < 0],
                key=lambda x: x["variacion_pct"],
            )[:8],
            "charts": {
                "comparativa": {
                    "labels": ["Período anterior", "Período actual"],
                    "values": [citas_anterior, citas_actual],
                },
                "mensual": {
                    "labels": [m for m, _ in por_mes_actual],
                    "values": [c for _, c in por_mes_actual],
                },
                "horas": {"labels": labels_hora, "values": values_hora},
                "pacientes": {
                    "labels": [n for n, _ in pacientes_frecuentes[:8]],
                    "values": [c for _, c in pacientes_frecuentes[:8]],
                },
                "servicios_var": {
                    "labels": [s["servicio"] for s in servicios_variacion[:10]],
                    "values": [
                        s["variacion_pct"] if s["variacion_pct"] is not None else 0
                        for s in servicios_variacion[:10]
                    ],
                    "actual": [
                        s["periodo_actual"] for s in servicios_variacion[:10]
                    ],
                    "anterior": [
                        s["periodo_anterior"] for s in servicios_variacion[:10]
                    ],
                },
            },
        }

    @staticmethod
    def _pct_change(anterior, actual):
        if anterior == 0:
            return 100.0 if actual > 0 else 0.0
        return round((actual - anterior) / anterior * 100, 1)

    @staticmethod
    def to_llm_payload(data: dict) -> dict:
        return {
            "periodos": {
                "actual": data["periodo_actual"],
                "anterior": data["periodo_anterior"],
            },
            "comparativa_reservas": data["comparativa_reservas"],
            "tendencia_mensual": (data.get("tendencia_mensual") or [])[-8:],
            "horarios": data.get("horarios_actividad"),
            "clientes_frecuentes": (data.get("clientes_frecuentes") or [])[:6],
            "servicios_al_alza": (data.get("servicios_crecimiento") or [])[:5],
            "servicios_a_la_baja": (data.get("servicios_disminucion") or [])[:5],
        }
