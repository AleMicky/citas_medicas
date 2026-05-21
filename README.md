# Citas Médicas

Sistema web para gestión de citas médicas, desarrollado con **Flask**, **SQLAlchemy** y **MySQL**.

## Requisitos

- Python 3.11 o superior
- [Docker](https://www.docker.com/) y Docker Compose
- Git (opcional)

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone <url-del-repositorio>
cd citas_medicas
```

### 2. Levantar MySQL con Docker

```bash
docker compose up -d
```

Esto inicia MySQL en el puerto **3307** (mapeado desde el 3306 del contenedor) con:

- Base de datos: `citas_medicas`
- Usuario: `root`
- Contraseña: `12345678`

Comprueba que el contenedor esté en ejecución:

```bash
docker compose ps
```

Espera unos segundos a que MySQL termine de iniciar antes de migrar.

### 3. Configurar variables de entorno

Copia la plantilla y ajusta los valores si hace falta:

```bash
cp .env.template .env
```

El archivo `.env` no se sube a Git. Los valores por defecto coinciden con `docker-compose.yml`:

| Variable      | Valor por defecto |
|---------------|-------------------|
| `DB_HOST`     | `localhost`       |
| `DB_PORT`     | `3307`            |
| `DB_NAME`     | `citas_medicas`   |
| `DB_USER`     | `root`            |
| `DB_PASSWORD` | `12345678`        |

Cambia `SECRET_KEY` en producción por una clave segura y aleatoria.

### 4. Crear y activar el entorno virtual

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 5. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 6. Aplicar migraciones (crear tablas)

Con el venv activado y MySQL en marcha:

```bash
flask db upgrade
```

Esto aplica las migraciones de la carpeta `migrations/` y crea las tablas en la base de datos.

Comandos útiles de migraciones:

```bash
flask db current    # versión actual de la BD
flask db history    # historial de migraciones
```

Si cambias los modelos en el futuro:

```bash
flask db migrate -m "descripción del cambio"
flask db upgrade
```

### 7. Ejecutar la aplicación

```bash
python run.py
```

O con Flask:

```bash
flask run
```

Abre en el navegador: [http://127.0.0.1:5001](http://127.0.0.1:5001)

## Reporte 1 — Análisis general del sistema

Ruta: **`/reportes`**. Incluye métricas generales (usuarios, pacientes, reservas/citas, servicios más solicitados, profesional más demandado), **gráfica principal** (evolución mensual), gráficas secundarias, tabla de indicadores y **análisis automático con IA** (OpenAI) al cargar el reporte. Botón *Regenerar IA* para actualizar el texto.

## Reporte 2 — Tendencias y comportamiento

Ruta: **`/reportes/tendencias`**. Analiza patrones: tendencia de reservas (período actual vs anterior), horarios con mayor actividad, pacientes frecuentes, servicios en crecimiento o disminución. Incluye **gráficas comparativas** e **interpretación con IA** al cargar la página.

## Reporte 3 — Predicción y recomendación inteligente

Ruta: **`/reportes/prediccion`**. Incorpora IA al contexto del proyecto:

| Funcionalidad | Implementación |
|---------------|----------------|
| Predicción de demanda | Proyección estadística (media móvil + tendencia) próximos 3 meses |
| Recomendación de servicios | Reglas + IA según clasificación de especialidades |
| Detección de riesgos | Alertas (citas vencidas, pendientes, capacidad ociosa) |
| Clasificación automática | Alta / media / baja demanda por especialidad |
| Mejora de rendimiento | Sugerencias del sistema y de OpenAI |

Incluye **explicación del modelo**, **gráficos** (histórico vs proyección, clasificación) y **recomendaciones generadas**.

| Concepto del enunciado | En este sistema |
|------------------------|-----------------|
| Ventas / transacciones totales | Reservas (citas) histórico y en período |
| Usuarios registrados | Cuentas en `usuarios` |
| Servicios más solicitados | Especialidades con más citas |
| Reservas realizadas | Citas en el filtro de fechas |
| Productos más vendidos | Médico con más citas |

## Análisis con IA (OpenAI)

El módulo **Análisis IA** (`/ia`) y el **Reporte 1** envían un resumen agregado de la base de datos a [OpenAI](https://openai.com/) y muestran un informe en español con hallazgos y recomendaciones.

1. Crea una API key en [platform.openai.com/api-keys](https://platform.openai.com/api-keys).
2. Añade en tu `.env` (no subas este archivo a Git):

```env
OPENAI_API_KEY=sk-tu-clave-aqui
OPENAI_MODEL=gpt-4o-mini
OPENAI_MAX_TOKENS=900
```

Modelos: `gpt-4o-mini` (equilibrio), `gpt-3.5-turbo` (más rápido y barato), `gpt-4o` (más lento, mejor calidad). Menor `OPENAI_MAX_TOKENS` acorta la respuesta. Reinicia la app tras cambiar `.env`.

Los datos enviados a la API son **estadísticas agregadas**, sin nombres de pacientes ni información clínica sensible.

**Error SSL en macOS** (`CERTIFICATE_VERIFY_FAILED`): reinstalá dependencias (`pip install -r requirements.txt`; el proyecto usa `certifi`). Si persiste, ejecutá el script *Install Certificates.command* que viene con Python en macOS (carpeta de Python en Aplicaciones).

**Cuota / billing**: si aparece error de cuota insuficiente, configurá facturación en [platform.openai.com/account/billing](https://platform.openai.com/account/billing).

## Resumen rápido

```bash
docker compose up -d
cp .env.template .env
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
flask db upgrade
python run.py
```

## Estructura del proyecto

```
citas_medicas/
├── app/                 # Aplicación Flask (modelos, rutas, vistas, servicios IA)
├── migrations/          # Migraciones Alembic (versionar en Git)
├── docker-compose.yml   # MySQL en Docker
├── config.py            # Configuración y conexión a la BD
├── run.py               # Punto de entrada de la app
├── requirements.txt     # Dependencias Python
└── .env.template        # Plantilla de variables de entorno
```

## Detener servicios

```bash
docker compose down
```

Para eliminar también el volumen de datos de MySQL:

```bash
docker compose down -v
```

## Solución de problemas

**Error al conectar a MySQL**

- Verifica que Docker esté corriendo: `docker compose ps`
- Confirma que `DB_PORT` en `.env` sea `3307`
- Espera unos segundos tras `docker compose up -d` antes de `flask db upgrade`

**`flask: command not found`**

- Activa el entorno virtual: `source venv/bin/activate`
- Comprueba que exista `FLASK_APP=run.py` en `.env`

**Migraciones desactualizadas**

```bash
flask db upgrade
```

**«Permiso denegado» o página en blanco en el puerto 5000 (macOS)**

En Mac, el puerto **5000** lo usa **AirPlay Receiver** del sistema. El navegador puede responder con *403 Forbidden* / *permiso denegado* en lugar de la app Flask.

Solución recomendada: usar el puerto **5001** (ya configurado en `run.py` y `.env`):

```bash
python run.py
# Abrir http://127.0.0.1:5001
```

Alternativa: desactivar AirPlay en *Ajustes del sistema → General → AirDrop y Handoff → Receptor de AirPlay*.
