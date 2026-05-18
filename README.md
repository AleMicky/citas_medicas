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

Abre en el navegador: [http://127.0.0.1:5000](http://127.0.0.1:5000)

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
├── app/                 # Aplicación Flask (modelos, rutas, vistas)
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
