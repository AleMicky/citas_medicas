import json
from datetime import date, timedelta

from flask import flash, render_template, request

from app.services.analytics_snapshot_service import AnalyticsSnapshotService
from app.services.openai_service import OpenAIError, OpenAIService


class IAController:
    @staticmethod
    def index():
        desde = request.values.get("desde", "")
        hasta = request.values.get("hasta", "")
        snapshot = AnalyticsSnapshotService.build(desde, hasta)
        analisis = None
        error_ia = None

        if request.method == "POST":
            if not OpenAIService.is_configured():
                flash(
                    "Configure OPENAI_API_KEY en .env para usar el análisis con IA.",
                    "warning",
                )
            else:
                try:
                    payload_llm = AnalyticsSnapshotService.to_llm_payload(snapshot)
                    analisis = OpenAIService.analyze_clinic_data(payload_llm)
                    flash("Análisis generado correctamente.", "success")
                except OpenAIError as exc:
                    error_ia = str(exc)
                    flash(error_ia, "danger")

        return render_template(
            "ia/index.html",
            desde=desde,
            hasta=hasta,
            snapshot=snapshot,
            snapshot_json=json.dumps(snapshot, ensure_ascii=False, indent=2),
            analisis=analisis,
            error_ia=error_ia,
            ia_configurada=OpenAIService.is_configured(),
            hoy=date.today(),
            default_desde=(date.today() - timedelta(days=365)).isoformat(),
        )
