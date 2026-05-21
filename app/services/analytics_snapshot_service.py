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


def _cita_bounds(desde_d, hasta_d):
    desde_dt = hasta_dt = None
    if desde_d:
        desde_dt = datetime.combine(desde_d, time.min)
    if hasta_d:
        hasta_dt = datetime.combine(hasta_d, time.max)
    if desde_dt and hasta_dt and desde_dt > hasta_dt:
        return None, None, True
    return desde_dt, hasta_dt, False


def _filter_citas(query, desde_dt, hasta_dt):
    if desde_dt is not None:
        query = query.filter(Cita.fecha >= desde_dt)
    if hasta_dt is not None:
        query = query.filter(Cita.fecha <= hasta_dt)
    return query


class AnalyticsSnapshotService:
    @staticmethod
    def to_llm_payload(snapshot: dict) -> dict:
        """Versión reducida para la API (menos tokens = respuesta más rápida)."""
        por_mes = snapshot.get("citas_por_mes") or []
        if len(por_mes) > 8:
            por_mes = por_mes[-8:]

        return {
            "filtro": snapshot.get("filtro_fechas"),
            "catalogo": snapshot.get("catalogo"),
            "citas_en_criterio": snapshot.get("citas_en_criterio"),
            "por_estado": (snapshot.get("citas_por_estado") or [])[:6],
            "top_especialidad": (snapshot.get("citas_por_especialidad_top") or [])[:5],
            "por_mes": por_mes,
            "top_medicos": (snapshot.get("medicos_mas_citas") or [])[:5],
            "medicos_sin_citas": (snapshot.get("medicos_sin_citas_registradas") or [])[:5],
            "alertas": snapshot.get("alertas_operativas"),
        }

    @staticmethod
    def build(desde_str=None, hasta_str=None):
        desde_d = _parse_date(desde_str)
        hasta_d = _parse_date(hasta_str)
        desde_dt, hasta_dt, invertido = _cita_bounds(desde_d, hasta_d)

        ahora = datetime.now()
        en_siete = ahora + timedelta(days=7)

        q_citas = Cita.query
        q_citas = _filter_citas(q_citas, desde_dt, hasta_dt)

        por_estado = (
            _filter_citas(
                db.session.query(Cita.estado, func.count(Cita.id)).select_from(Cita),
                desde_dt,
                hasta_dt,
            )
            .group_by(Cita.estado)
            .order_by(func.count(Cita.id).desc())
            .all()
        )

        por_especialidad = (
            _filter_citas(
                db.session.query(Especialidad.nombre, func.count(Cita.id))
                .select_from(Cita)
                .join(Medico, Cita.medico_id == Medico.id)
                .join(Especialidad, Medico.especialidad_id == Especialidad.id),
                desde_dt,
                hasta_dt,
            )
            .group_by(Especialidad.id, Especialidad.nombre)
            .order_by(func.count(Cita.id).desc())
            .limit(8)
            .all()
        )

        mes_expr = func.date_format(Cita.fecha, "%Y-%m")
        por_mes = (
            _filter_citas(
                db.session.query(mes_expr, func.count(Cita.id)).select_from(Cita),
                desde_dt,
                hasta_dt,
            )
            .group_by(mes_expr)
            .order_by(mes_expr)
            .all()
        )

        top_medicos = (
            _filter_citas(
                db.session.query(Medico.nombre, func.count(Cita.id))
                .select_from(Cita)
                .join(Medico, Cita.medico_id == Medico.id),
                desde_dt,
                hasta_dt,
            )
            .group_by(Medico.id, Medico.nombre)
            .order_by(func.count(Cita.id).desc())
            .limit(8)
            .all()
        )

        medicos_sin_citas = (
            db.session.query(Medico.nombre, Especialidad.nombre)
            .join(Especialidad, Medico.especialidad_id == Especialidad.id)
            .outerjoin(Cita, Cita.medico_id == Medico.id)
            .filter(Cita.id.is_(None))
            .limit(8)
            .all()
        )

        citas_proximas = (
            Cita.query.filter(
                Cita.fecha >= ahora,
                Cita.fecha <= en_siete,
                Cita.estado.in_(("Pendiente", "Confirmada")),
            )
            .count()
        )

        citas_atrasadas_pendientes = (
            Cita.query.filter(
                Cita.fecha < ahora,
                Cita.estado == "Pendiente",
            )
            .count()
        )

        return {
            "generado_en": ahora.isoformat(timespec="seconds"),
            "filtro_fechas": {
                "desde": desde_d.isoformat() if desde_d else None,
                "hasta": hasta_d.isoformat() if hasta_d else None,
                "rango_invalido": invertido,
            },
            "catalogo": {
                "especialidades": Especialidad.query.count(),
                "medicos": Medico.query.count(),
                "pacientes": Paciente.query.count(),
                "citas_total_historico": Cita.query.count(),
            },
            "citas_en_criterio": q_citas.count(),
            "citas_por_estado": [
                {"estado": e or "Sin estado", "cantidad": c} for e, c in por_estado
            ],
            "citas_por_especialidad_top": [
                {"especialidad": n, "cantidad": c} for n, c in por_especialidad
            ],
            "citas_por_mes": [{"mes": m, "cantidad": c} for m, c in por_mes],
            "medicos_mas_citas": [
                {"medico": n, "cantidad": c} for n, c in top_medicos
            ],
            "medicos_sin_citas_registradas": [
                {"medico": m, "especialidad": e} for m, e in medicos_sin_citas
            ],
            "alertas_operativas": {
                "citas_proximas_7_dias_pendiente_o_confirmada": citas_proximas,
                "citas_pasadas_aun_pendientes": citas_atrasadas_pendientes,
            },
        }
