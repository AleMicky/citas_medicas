from datetime import date, datetime, time, timedelta

from flask import render_template, request, flash
from sqlalchemy import func

from app import db
from app.models.cita import Cita
from app.models.paciente import Paciente
from app.models.medico import Medico
from app.models.especialidad import Especialidad


def _parse_date_arg(name):
    raw = (request.args.get(name) or "").strip()
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError:
        return None


def _cita_datetime_bounds(desde_d, hasta_d):
    """Convierte fechas de filtro a datetime inclusive para consultas."""
    desde_dt = None
    hasta_dt = None
    if desde_d:
        desde_dt = datetime.combine(desde_d, time.min)
    if hasta_d:
        hasta_dt = datetime.combine(hasta_d, time.max)
    if desde_dt and hasta_dt and desde_dt > hasta_dt:
        return None, None, True
    return desde_dt, hasta_dt, False


def _apply_cita_filters(stmt, desde_dt, hasta_dt):
    if desde_dt is not None:
        stmt = stmt.filter(Cita.fecha >= desde_dt)
    if hasta_dt is not None:
        stmt = stmt.filter(Cita.fecha <= hasta_dt)
    return stmt


class ReportesController:
    @staticmethod
    def index():
        desde_d = _parse_date_arg("desde")
        hasta_d = _parse_date_arg("hasta")
        if (request.args.get("desde") or "").strip() and desde_d is None:
            flash("La fecha «desde» no es válida (use AAAA-MM-DD).", "warning")
        if (request.args.get("hasta") or "").strip() and hasta_d is None:
            flash("La fecha «hasta» no es válida (use AAAA-MM-DD).", "warning")

        desde_dt, hasta_dt, invertido = _cita_datetime_bounds(desde_d, hasta_d)
        if invertido:
            flash("El rango de fechas es inválido: «desde» debe ser anterior a «hasta».", "warning")
            desde_dt = hasta_dt = None

        # --- Conteos globales (catálogo) ---
        total_especialidades = Especialidad.query.count()
        total_medicos = Medico.query.count()
        total_pacientes = Paciente.query.count()
        total_citas_global = Cita.query.count()

        # --- Citas en rango (o todas si no hay filtro) ---
        q_citas = Cita.query
        q_citas = _apply_cita_filters(q_citas, desde_dt, hasta_dt)
        total_citas_filtradas = q_citas.count()

        # --- Agrupación: citas por estado ---
        q_estado = db.session.query(Cita.estado, func.count(Cita.id)).select_from(Cita)
        q_estado = _apply_cita_filters(q_estado, desde_dt, hasta_dt)
        por_estado = (
            q_estado.group_by(Cita.estado).order_by(func.count(Cita.id).desc()).all()
        )
        suma_por_estado = sum(c for _, c in por_estado) if por_estado else 0
        filas_estado = []
        for estado, cnt in por_estado:
            pct = (cnt / suma_por_estado * 100) if suma_por_estado else 0
            filas_estado.append(
                {"estado": estado or "Sin estado", "conteo": cnt, "porcentaje": round(pct, 1)}
            )

        # --- Agrupación: citas por especialidad (vía médico) ---
        q_esp = (
            db.session.query(Especialidad.nombre, func.count(Cita.id))
            .select_from(Cita)
            .join(Medico, Cita.medico_id == Medico.id)
            .join(Especialidad, Medico.especialidad_id == Especialidad.id)
        )
        q_esp = _apply_cita_filters(q_esp, desde_dt, hasta_dt)
        por_especialidad = (
            q_esp.group_by(Especialidad.id, Especialidad.nombre)
            .order_by(func.count(Cita.id).desc())
            .all()
        )
        suma_esp = sum(c for _, c in por_especialidad) if por_especialidad else 0
        filas_especialidad = []
        for nombre, cnt in por_especialidad:
            pct = (cnt / suma_esp * 100) if suma_esp else 0
            filas_especialidad.append(
                {"nombre": nombre, "conteo": cnt, "porcentaje": round(pct, 1)}
            )

        # --- Agrupación temporal: por mes (MySQL date_format) ---
        mes_expr = func.date_format(Cita.fecha, "%Y-%m")
        q_mes = db.session.query(mes_expr, func.count(Cita.id)).select_from(Cita)
        q_mes = _apply_cita_filters(q_mes, desde_dt, hasta_dt)
        por_mes = q_mes.group_by(mes_expr).order_by(mes_expr).all()

        acum = 0
        filas_mes = []
        labels_mes = []
        data_mes = []
        for mes, cnt in por_mes:
            acum += cnt
            filas_mes.append({"mes": mes, "conteo": cnt, "sumatoria_acumulada": acum})
            labels_mes.append(mes)
            data_mes.append(cnt)

        # --- Agrupación: top médicos por cantidad de citas ---
        q_med = (
            db.session.query(Medico.nombre, func.count(Cita.id))
            .select_from(Cita)
            .join(Medico, Cita.medico_id == Medico.id)
        )
        q_med = _apply_cita_filters(q_med, desde_dt, hasta_dt)
        por_medico = (
            q_med.group_by(Medico.id, Medico.nombre)
            .order_by(func.count(Cita.id).desc())
            .limit(15)
            .all()
        )
        suma_med = sum(c for _, c in por_medico) if por_medico else 0
        filas_medico = []
        for nombre, cnt in por_medico:
            pct = (cnt / suma_med * 100) if suma_med else 0
            filas_medico.append(
                {"nombre": nombre, "conteo": cnt, "porcentaje": round(pct, 1)}
            )

        # --- Sumatoria simple: total de conteos en agrupación médico (verificación) ---
        sumatoria_citas_agrupadas_medico = suma_med

        # --- Tabla principal: filas de indicadores ---
        tabla_principal = [
            {
                "indicador": "Especialidades registradas",
                "valor": total_especialidades,
                "tipo": "Conteo",
            },
            {
                "indicador": "Médicos registrados",
                "valor": total_medicos,
                "tipo": "Conteo",
            },
            {
                "indicador": "Pacientes registrados",
                "valor": total_pacientes,
                "tipo": "Conteo",
            },
            {
                "indicador": "Total de citas (histórico)",
                "valor": total_citas_global,
                "tipo": "Conteo",
            },
            {
                "indicador": "Citas en el criterio actual",
                "valor": total_citas_filtradas,
                "tipo": "Conteo / filtro",
            },
            {
                "indicador": "Suma de citas por estado (debe coincidir con el criterio)",
                "valor": suma_por_estado,
                "tipo": "Sumatoria (Σ grupos)",
            },
            {
                "indicador": "Suma de citas por especialidad (top mostradas)",
                "valor": suma_esp,
                "tipo": "Sumatoria (Σ grupos)",
            },
            {
                "indicador": "Suma de citas en ranking de médicos (hasta 15)",
                "valor": sumatoria_citas_agrupadas_medico,
                "tipo": "Sumatoria (Σ grupos)",
            },
        ]

        chart_bundle = {
            "estados": {
                "labels": [f["estado"] for f in filas_estado],
                "values": [f["conteo"] for f in filas_estado],
            },
            "mensual": {
                "labels": labels_mes,
                "values": data_mes,
            },
            "especialidades": {
                "labels": [f["nombre"] for f in filas_especialidad],
                "values": [f["conteo"] for f in filas_especialidad],
            },
        }
        if not chart_bundle["estados"]["labels"]:
            chart_bundle["estados"] = {"labels": ["Sin citas"], "values": [0]}
        if not chart_bundle["mensual"]["labels"]:
            chart_bundle["mensual"] = {"labels": ["Sin datos"], "values": [0]}
        if not chart_bundle["especialidades"]["labels"]:
            chart_bundle["especialidades"] = {"labels": ["Sin datos"], "values": [0]}

        return render_template(
            "reportes/index.html",
            desde=request.args.get("desde", ""),
            hasta=request.args.get("hasta", ""),
            tabla_principal=tabla_principal,
            filas_estado=filas_estado,
            filas_especialidad=filas_especialidad,
            filas_mes=filas_mes,
            filas_medico=filas_medico,
            total_citas_filtradas=total_citas_filtradas,
            chart_bundle=chart_bundle,
            hoy=date.today(),
            default_desde=(date.today() - timedelta(days=365)).isoformat(),
        )
