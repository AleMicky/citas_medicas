from datetime import date, datetime, time, timedelta

from flask import current_app, flash, render_template, request, session
from sqlalchemy import func

from app import db
from app.models.cita import Cita
from app.models.especialidad import Especialidad
from app.models.medico import Medico
from app.models.paciente import Paciente
from app.models.usuario import Usuario
from app.services.analytics_snapshot_service import AnalyticsSnapshotService
from app.services.openai_service import OpenAIError, OpenAIService
from app.services.prediction_analytics_service import PredictionAnalyticsService
from app.services.trends_analytics_service import TrendsAnalyticsService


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
    def _ia_cache_key(desde_s, hasta_s):
        return f"reporte1_ia_{desde_s or 'all'}_{hasta_s or 'all'}"

    @staticmethod
    def _obtener_analisis_ia(desde_s, hasta_s, forzar=False):
        cache_key = ReportesController._ia_cache_key(desde_s, hasta_s)
        if not forzar and cache_key in session:
            return session[cache_key], None, True

        if not OpenAIService.is_configured():
            return None, None, False

        snapshot = AnalyticsSnapshotService.build(desde_s, hasta_s)
        payload = AnalyticsSnapshotService.to_llm_payload(snapshot)
        try:
            texto = OpenAIService.analyze_clinic_data(payload)
            session[cache_key] = texto
            return texto, None, False
        except OpenAIError as exc:
            return None, str(exc), False

    @staticmethod
    def _ia_cache_key_tendencias(desde_s, hasta_s):
        return f"reporte2_ia_{desde_s or 'auto'}_{hasta_s or 'auto'}"

    @staticmethod
    def _obtener_analisis_ia_tendencias(desde_s, hasta_s, forzar=False):
        cache_key = ReportesController._ia_cache_key_tendencias(desde_s, hasta_s)
        if not forzar and cache_key in session:
            return session[cache_key], None, True

        if not OpenAIService.is_configured():
            return None, None, False

        datos = TrendsAnalyticsService.build(desde_s, hasta_s)
        payload = TrendsAnalyticsService.to_llm_payload(datos)
        try:
            texto = OpenAIService.analyze_trends_data(payload)
            session[cache_key] = texto
            return texto, None, False
        except OpenAIError as exc:
            return None, str(exc), False

    @staticmethod
    def _ia_cache_key_prediccion():
        return "reporte3_ia_v1"

    @staticmethod
    def _obtener_analisis_ia_prediccion(forzar=False):
        cache_key = ReportesController._ia_cache_key_prediccion()
        if not forzar and cache_key in session:
            return session[cache_key], None, True

        if not OpenAIService.is_configured():
            return None, None, False

        datos = PredictionAnalyticsService.build()
        payload = PredictionAnalyticsService.to_llm_payload(datos)
        try:
            texto = OpenAIService.analyze_predictions_data(payload)
            session[cache_key] = texto
            return texto, None, False
        except OpenAIError as exc:
            return None, str(exc), False

    @staticmethod
    def prediccion():
        datos = PredictionAnalyticsService.build()
        pron = datos["pronostico"]

        modelo_info = {
            "nombre": current_app.config.get("OPENAI_MODEL") or "gpt-4o-mini",
            "proveedor": "OpenAI",
            "pronostico_estadistico": (
                "Media móvil de los últimos meses + tendencia lineal "
                "para estimar los próximos 3 meses de reservas."
            ),
            "ia_generativa": (
                "El LLM interpreta proyecciones, riesgos y clasificación "
                "para redactar recomendaciones en lenguaje natural."
            ),
            "limitaciones": (
                "No es un modelo de machine learning entrenado; las predicciones "
                "son estimaciones simples y deben validarse con el equipo operativo."
            ),
        }

        forzar_ia = request.args.get("refrescar_ia") == "1"
        analisis_ia, error_ia, ia_desde_cache = ReportesController._obtener_analisis_ia_prediccion(
            forzar=forzar_ia
        )
        if forzar_ia and analisis_ia:
            flash("Recomendaciones IA actualizadas.", "success")
        if error_ia:
            flash(error_ia, "danger")

        chart_bundle = datos["charts"]
        if not chart_bundle["demanda"]["labels_hist"]:
            chart_bundle["demanda"]["labels_hist"] = ["Sin histórico"]
            chart_bundle["demanda"]["values_hist"] = [0]

        return render_template(
            "reportes/prediccion.html",
            datos=datos,
            pronostico=pron,
            modelo_info=modelo_info,
            chart_bundle=chart_bundle,
            analisis_ia=analisis_ia,
            error_ia=error_ia,
            ia_desde_cache=ia_desde_cache,
            ia_configurada=OpenAIService.is_configured(),
        )

    @staticmethod
    def tendencias():
        desde_s = request.args.get("desde", "")
        hasta_s = request.args.get("hasta", "")
        if (desde_s or "").strip() and _parse_date_arg("desde") is None:
            flash("La fecha «desde» no es válida (use AAAA-MM-DD).", "warning")
        if (hasta_s or "").strip() and _parse_date_arg("hasta") is None:
            flash("La fecha «hasta» no es válida (use AAAA-MM-DD).", "warning")

        datos = TrendsAnalyticsService.build(desde_s, hasta_s)
        comp = datos["comparativa_reservas"]
        hora_pico = datos["horarios_actividad"].get("hora_pico")

        insights = [
            {
                "titulo": "Tendencia de reservas",
                "valor": f"{comp['variacion_pct']:+.1f} %"
                if comp["variacion_pct"] is not None
                else "—",
                "icono": "bi-graph-up-arrow",
                "descripcion": f"Actual: {comp['periodo_actual']} vs anterior: {comp['periodo_anterior']}",
            },
            {
                "titulo": "Horario pico",
                "valor": f"{hora_pico:02d}:00" if hora_pico is not None else "—",
                "icono": "bi-clock",
                "descripcion": "Mayor concentración de citas en el período",
            },
            {
                "titulo": "Cliente más frecuente",
                "valor": datos["clientes_frecuentes"][0]["paciente"]
                if datos["clientes_frecuentes"]
                else "—",
                "subvalor": (
                    f"{datos['clientes_frecuentes'][0]['reservas']} reservas"
                    if datos["clientes_frecuentes"]
                    else ""
                ),
                "icono": "bi-person-heart",
                "descripcion": "Paciente con más citas agendadas",
            },
            {
                "titulo": "Servicio en mayor alza",
                "valor": datos["servicios_crecimiento"][0]["servicio"]
                if datos["servicios_crecimiento"]
                else "—",
                "subvalor": (
                    f"{datos['servicios_crecimiento'][0]['variacion_pct']:+.1f} %"
                    if datos["servicios_crecimiento"]
                    and datos["servicios_crecimiento"][0]["variacion_pct"] is not None
                    else ""
                ),
                "icono": "bi-arrow-up-circle",
                "descripcion": "Especialidad vs período anterior",
            },
        ]

        forzar_ia = request.args.get("refrescar_ia") == "1"
        analisis_ia, error_ia, ia_desde_cache = ReportesController._obtener_analisis_ia_tendencias(
            desde_s, hasta_s, forzar=forzar_ia
        )
        if forzar_ia and analisis_ia:
            flash("Interpretación IA actualizada.", "success")
        if error_ia:
            flash(error_ia, "danger")

        chart_bundle = datos["charts"]
        if not chart_bundle["mensual"]["labels"]:
            chart_bundle["mensual"] = {"labels": ["Sin datos"], "values": [0]}
        if not chart_bundle["pacientes"]["labels"]:
            chart_bundle["pacientes"] = {"labels": ["Sin datos"], "values": [0]}
        if not chart_bundle["servicios_var"]["labels"]:
            chart_bundle["servicios_var"] = {
                "labels": ["Sin datos"],
                "values": [0],
                "actual": [0],
                "anterior": [0],
            }

        return render_template(
            "reportes/tendencias.html",
            desde=desde_s,
            hasta=hasta_s,
            datos=datos,
            insights=insights,
            chart_bundle=chart_bundle,
            analisis_ia=analisis_ia,
            error_ia=error_ia,
            ia_desde_cache=ia_desde_cache,
            ia_configurada=OpenAIService.is_configured(),
            hoy=date.today(),
            default_desde=(date.today() - timedelta(days=180)).isoformat(),
        )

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
        total_usuarios = Usuario.query.count()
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

        servicio_top = filas_especialidad[0]["nombre"] if filas_especialidad else "—"
        servicio_top_cantidad = filas_especialidad[0]["conteo"] if filas_especialidad else 0
        medico_top = filas_medico[0]["nombre"] if filas_medico else "—"
        medico_top_cantidad = filas_medico[0]["conteo"] if filas_medico else 0

        metricas_generales = [
            {
                "titulo": "Usuarios registrados",
                "valor": total_usuarios,
                "icono": "bi-person-gear",
                "descripcion": "Cuentas del sistema",
            },
            {
                "titulo": "Pacientes registrados",
                "valor": total_pacientes,
                "icono": "bi-people",
                "descripcion": "Personas en el catálogo",
            },
            {
                "titulo": "Reservas totales (histórico)",
                "valor": total_citas_global,
                "icono": "bi-calendar-check",
                "descripcion": "Citas agendadas desde el inicio",
            },
            {
                "titulo": "Reservas en el período",
                "valor": total_citas_filtradas,
                "icono": "bi-calendar-range",
                "descripcion": "Según filtro de fechas",
            },
            {
                "titulo": "Servicio más solicitado",
                "valor": servicio_top,
                "subvalor": f"{servicio_top_cantidad} citas",
                "icono": "bi-tags",
                "descripcion": "Especialidad con más citas",
            },
            {
                "titulo": "Profesional más demandado",
                "valor": medico_top,
                "subvalor": f"{medico_top_cantidad} citas",
                "icono": "bi-person-badge",
                "descripcion": "Médico con más citas en el período",
            },
        ]

        tabla_principal = [
            {
                "indicador": "Usuarios del sistema",
                "valor": total_usuarios,
                "tipo": "Conteo",
            },
            {
                "indicador": "Especialidades (servicios) registradas",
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
                "indicador": "Reservas / citas (histórico completo)",
                "valor": total_citas_global,
                "tipo": "Conteo",
            },
            {
                "indicador": "Reservas en el criterio actual",
                "valor": total_citas_filtradas,
                "tipo": "Conteo / filtro",
            },
            {
                "indicador": "Servicio más solicitado (especialidad)",
                "valor": f"{servicio_top} ({servicio_top_cantidad})",
                "tipo": "Ranking",
            },
            {
                "indicador": "Profesional con más reservas",
                "valor": f"{medico_top} ({medico_top_cantidad})",
                "tipo": "Ranking",
            },
        ]

        desde_s = request.args.get("desde", "")
        hasta_s = request.args.get("hasta", "")
        forzar_ia = request.args.get("refrescar_ia") == "1"
        analisis_ia, error_ia, ia_desde_cache = ReportesController._obtener_analisis_ia(
            desde_s, hasta_s, forzar=forzar_ia
        )
        if forzar_ia and analisis_ia:
            flash("Análisis IA actualizado.", "success")
        if error_ia:
            flash(error_ia, "danger")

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
            desde=desde_s,
            hasta=hasta_s,
            metricas_generales=metricas_generales,
            tabla_principal=tabla_principal,
            filas_estado=filas_estado,
            filas_especialidad=filas_especialidad,
            filas_mes=filas_mes,
            filas_medico=filas_medico,
            total_citas_filtradas=total_citas_filtradas,
            chart_bundle=chart_bundle,
            analisis_ia=analisis_ia,
            error_ia=error_ia,
            ia_desde_cache=ia_desde_cache,
            ia_configurada=OpenAIService.is_configured(),
            hoy=date.today(),
            default_desde=(date.today() - timedelta(days=365)).isoformat(),
        )
