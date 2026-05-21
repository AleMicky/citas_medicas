"""Cliente HTTP para la API de OpenAI (Chat Completions)."""

import json
import ssl
import urllib.error
import urllib.request

import certifi
from flask import current_app


class OpenAIError(Exception):
    pass


class OpenAIService:
    @staticmethod
    def _ssl_context():
        """Certificados CA de confianza (evita CERTIFICATE_VERIFY_FAILED en macOS)."""
        return ssl.create_default_context(cafile=certifi.where())

    @staticmethod
    def _config():
        api_key = (current_app.config.get("OPENAI_API_KEY") or "").strip()
        base_url = (
            current_app.config.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        ).rstrip("/")
        model = current_app.config.get("OPENAI_MODEL") or "gpt-4o-mini"
        timeout = int(current_app.config.get("OPENAI_TIMEOUT") or 60)
        max_tokens = int(current_app.config.get("OPENAI_MAX_TOKENS") or 900)
        return api_key, base_url, model, timeout, max_tokens

    @staticmethod
    def is_configured():
        api_key, _, _, _, _ = OpenAIService._config()
        return bool(api_key)

    @staticmethod
    def _http_error_message(status: int, detail: str) -> str:
        msg_lower = detail.lower()
        if (
            status in (402, 429)
            and (
                "insufficient_quota" in msg_lower
                or "billing" in msg_lower
                or "exceeded your current quota" in msg_lower
            )
        ) or status == 402:
            return (
                "Tu cuenta de OpenAI no tiene crédito o cuota disponible. "
                "Revisá facturación en https://platform.openai.com/account/billing "
                "y volvé a intentar."
            )
        if status == 401:
            return (
                "API key de OpenAI inválida o rechazada. "
                "Revisá OPENAI_API_KEY en .env y generá una nueva en "
                "https://platform.openai.com/api-keys"
            )
        if status == 429 and "rate" in msg_lower:
            return (
                "OpenAI limitó la frecuencia de peticiones. "
                "Esperá unos minutos e intentá de nuevo."
            )
        return f"OpenAI respondió con error HTTP {status}: {detail[:500]}"

    @staticmethod
    def _complete(system_prompt: str, user_prompt: str) -> str:
        api_key, base_url, model, timeout, max_tokens = OpenAIService._config()
        if not api_key:
            raise OpenAIError(
                "Falta OPENAI_API_KEY en el archivo .env. "
                "Obtén una clave en https://platform.openai.com/api-keys"
            )

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": max_tokens,
        }

        url = f"{base_url}/chat/completions"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                req, timeout=timeout, context=OpenAIService._ssl_context()
            ) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise OpenAIError(
                OpenAIService._http_error_message(exc.code, detail)
            ) from exc
        except urllib.error.URLError as exc:
            reason = exc.reason
            if isinstance(reason, ssl.SSLError):
                raise OpenAIError(
                    "Error SSL al conectar con OpenAI. Ejecutá "
                    "`pip install -r requirements.txt` (incluye certifi) o, en macOS, "
                    "el script «Install Certificates.command» de tu instalación de Python."
                ) from exc
            raise OpenAIError(
                f"No se pudo conectar con OpenAI: {reason}"
            ) from exc
        except TimeoutError as exc:
            raise OpenAIError(
                "La solicitud a OpenAI excedió el tiempo de espera."
            ) from exc

        try:
            return body["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise OpenAIError(
                "Respuesta inesperada de OpenAI. Revise el modelo y la API key."
            ) from exc

    @staticmethod
    def analyze_clinic_data(snapshot: dict) -> str:
        datos_json = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
        system_prompt = (
            "Analista de operaciones de clínica. Español, tono profesional y breve. "
            "Solo datos del JSON; no inventes cifras. "
            "Markdown con 5 secciones (máx. 2 viñetas cortas por sección, salvo recomendaciones con 3): "
            "## Resumen ejecutivo ## Hallazgos principales ## Recomendaciones operativas "
            "## Alertas y riesgos ## Próximos pasos sugeridos"
        )
        user_prompt = (
            "Analiza este snapshot de citas médicas: patrones, desbalances y mejoras de agenda. "
            "Sé conciso.\n"
            f"{datos_json}"
        )
        return OpenAIService._complete(system_prompt, user_prompt)

    @staticmethod
    def analyze_trends_data(trends: dict) -> str:
        datos_json = json.dumps(trends, ensure_ascii=False, separators=(",", ":"))
        system_prompt = (
            "Experto en análisis de tendencias de una clínica. Español, breve y accionable. "
            "Solo usa el JSON. Markdown con: "
            "## Tendencias detectadas ## Horarios y demanda ## Clientes y servicios "
            "## Oportunidades ## Recomendaciones (máx. 3 viñetas)"
        )
        user_prompt = (
            "Interpreta tendencias y comportamiento: evolución de reservas, horarios pico, "
            "pacientes frecuentes, servicios en crecimiento o caída. Sé conciso.\n"
            f"{datos_json}"
        )
        return OpenAIService._complete(system_prompt, user_prompt)

    @staticmethod
    def analyze_predictions_data(payload: dict) -> str:
        datos_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        system_prompt = (
            "Consultor de planificación para clínica. Español, claro y accionable. "
            "Combina proyección estadística y datos operativos. No inventes cifras. "
            "Markdown: ## Predicción de demanda ## Riesgos detectados "
            "## Recomendación de servicios ## Clasificación y prioridades "
            "## Sugerencias de rendimiento (3-5 viñetas)"
        )
        user_prompt = (
            "Genera predicción interpretada, recomendación de especialidades/servicios, "
            "riesgos y sugerencias de mejora según este JSON:\n"
            f"{datos_json}"
        )
        return OpenAIService._complete(system_prompt, user_prompt)
