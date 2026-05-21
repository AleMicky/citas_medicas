#!/usr/bin/env bash
# =============================================================================
# Setup Git — 3 reportes / 3 personas (interactivo)
# Remotos: SSH git@github.com:AleMicky/citas_medicas.git
#          HTTPS https://github.com/AleMicky/citas_medicas.git
#
# Uso:
#   chmod +x setup_git_reportes.sh
#   ./setup_git_reportes.sh
# =============================================================================

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GITHUB_USER="AleMicky"
REPO_NAME="citas_medicas"
REMOTE_SSH="git@github.com:${GITHUB_USER}/${REPO_NAME}.git"
REMOTE_HTTPS="https://github.com/${GITHUB_USER}/${REPO_NAME}.git"

cd "$REPO_DIR"

echo ""
echo "=============================================="
echo "  Citas Médicas — Setup Git (3 reportes)"
echo "=============================================="
echo ""

# --- Datos de tu cuenta Git (solo este repositorio, no global) ---
read -r -p "Tu nombre para commits (ej. Hyomin García): " GIT_NAME
read -r -p "Tu email para commits (ej. tu@correo.com): " GIT_EMAIL

echo ""
echo "¿Cómo conectar con GitHub?"
echo "  1) SSH  — $REMOTE_SSH"
echo "      (necesitás clave SSH en GitHub: Settings → SSH keys)"
echo "  2) HTTPS — $REMOTE_HTTPS"
echo "      (al hacer push: usuario de GitHub + Personal Access Token, no la contraseña normal)"
echo "  3) Otra URL (la escribís vos)"
read -r -p "Elegí 1, 2 o 3 [Enter = 1 SSH]: " TIPO_REMOTE
TIPO_REMOTE="${TIPO_REMOTE:-1}"

case "$TIPO_REMOTE" in
  1)
    REMOTE_URL="$REMOTE_SSH"
    ;;
  2)
    REMOTE_URL="$REMOTE_HTTPS"
    ;;
  3)
    read -r -p "Pegá la URL completa del remoto: " REMOTE_URL
    if [[ -z "${REMOTE_URL// }" ]]; then
      echo "URL vacía. Salida."
      exit 1
    fi
    ;;
  *)
    echo "Opción inválida. Usando SSH por defecto."
    REMOTE_URL="$REMOTE_SSH"
    ;;
esac

echo "→ Remoto: $REMOTE_URL"

echo ""
echo "¿Qué vas a hacer?"
echo "  0) Solo recuperar Git (init + conectar + bajar main)"
echo "  1) Persona 1 — Reporte estadísticas  → feature/reporte1-estadisticas"
echo "  2) Persona 2 — Reporte tendencias    → feature/reporte2-tendencias"
echo "  3) Persona 3 — Reporte predicción    → feature/reporte3-prediccion"
read -r -p "Elegí 0, 1, 2 o 3: " OPCION

if [[ ! "$OPCION" =~ ^[0123]$ ]]; then
  echo "Opción inválida. Salida."
  exit 1
fi

confirm_push() {
  echo ""
  read -r -p "¿Hacer git push a GitHub ahora? (s/n): " PUSH_OK
  [[ "${PUSH_OK,,}" == "s" || "${PUSH_OK,,}" == "si" || "${PUSH_OK,,}" == "sí" ]]
}

git_local_identity() {
  if [[ -d .git ]]; then
    git config user.name "$GIT_NAME"
    git config user.email "$GIT_EMAIL"
  fi
}

init_repo() {
  if [[ ! -d .git ]]; then
    echo ""
    echo "→ git init"
    git init
  else
    echo ""
    echo "→ Ya existe .git (se reutiliza)"
  fi

  if git remote get-url origin &>/dev/null; then
    echo "→ Remoto origin ya configurado"
    read -r -p "¿Cambiar URL del remoto? (s/n): " CAMBIAR
    if [[ "${CAMBIAR,,}" == "s" || "${CAMBIAR,,}" == "si" ]]; then
      git remote set-url origin "$REMOTE_URL"
    fi
  else
    git remote add origin "$REMOTE_URL"
  fi

  echo "→ git fetch origin"
  git fetch origin

  if git show-ref --verify --quiet refs/heads/main; then
    git checkout main
    git pull origin main || true
  elif [[ -n "$(git status --porcelain 2>/dev/null)" ]] || [[ -z "$(git rev-parse HEAD 2>/dev/null)" ]]; then
    echo "→ Carpeta con proyecto local: commit + merge (no borra archivos)"
    git add -A
    if ! git rev-parse HEAD &>/dev/null; then
      git commit -m "respaldo: proyecto local antes de enlazar con GitHub"
    fi
    git branch -M main 2>/dev/null || git checkout -B main
    git merge origin/main --allow-unrelated-histories -m "Enlazar con main de GitHub" || true
  else
    git checkout -b main origin/main
  fi

  git_local_identity
  echo ""
  echo "✓ Repositorio listo. Rama actual: $(git branch --show-current)"
}

commit_persona_1() {
  git checkout main
  git pull origin main || true
  git checkout -B feature/reporte1-estadisticas

  git add \
    app/services/analytics_snapshot_service.py \
    app/templates/reportes/index.html \
    app/templates/reportes/_menu.html \
    app/static/js/reportes.js \
    app/services/openai_service.py \
    app/controllers/reportes_controller.py \
    app/routes/reportes_routes.py \
    app/templates/dashboard.html \
    app/templates/base.html \
    app/static/css/app.css \
    config.py \
    .env.template 2>/dev/null || true

  git status --short
  git commit -m "feat(reportes): reporte de estadísticas con análisis IA" || {
    echo "No hay cambios nuevos para commitear (¿ya estaba todo en main?)."
    return 0
  }
}

commit_persona_2() {
  git checkout main
  git pull origin main || true
  git checkout -B feature/reporte2-tendencias

  git add \
    app/services/trends_analytics_service.py \
    app/templates/reportes/tendencias.html \
    app/static/js/reportes-tendencias.js \
    app/services/openai_service.py \
    app/controllers/reportes_controller.py \
    app/routes/reportes_routes.py \
    app/templates/reportes/_menu.html 2>/dev/null || true

  git status --short
  git commit -m "feat(reportes): reporte de tendencias con análisis IA" || {
    echo "No hay cambios nuevos para commitear."
    return 0
  }
}

commit_persona_3() {
  git checkout main
  git pull origin main || true
  git checkout -B feature/reporte3-prediccion

  git add \
    app/services/prediction_analytics_service.py \
    app/templates/reportes/prediccion.html \
    app/static/js/reportes-prediccion.js \
    app/services/openai_service.py \
    app/controllers/reportes_controller.py \
    app/routes/reportes_routes.py \
    app/templates/reportes/_menu.html \
    app/controllers/ia_controller.py \
    app/routes/ia_routes.py \
    app/templates/ia/index.html 2>/dev/null || true

  git status --short
  git commit -m "feat(reportes): reporte de predicción y módulo IA" || {
    echo "No hay cambios nuevos para commitear."
    return 0
  }
}

# --- Ejecución ---
case "$OPCION" in
  0)
    init_repo
    echo ""
    echo "Listo. Cuando quieras subir tu reporte, volvé a ejecutar:"
    echo "  ./setup_git_reportes.sh"
    echo "y elegí 1, 2 o 3."
    ;;
  1)
    init_repo
    commit_persona_1
    RAMA="feature/reporte1-estadisticas"
    if confirm_push; then
      git push -u origin "$RAMA"
      echo ""
      echo "✓ Push hecho. Abrí Pull Request:"
      echo "  https://github.com/AleMicky/citas_medicas/compare/main...$RAMA"
    else
      echo ""
      echo "Commit local listo. Cuando quieras subir:"
      echo "  git push -u origin $RAMA"
    fi
    ;;
  2)
    init_repo
    commit_persona_2
    RAMA="feature/reporte2-tendencias"
    if confirm_push; then
      git push -u origin "$RAMA"
      echo ""
      echo "✓ Push hecho. Abrí Pull Request:"
      echo "  https://github.com/AleMicky/citas_medicas/compare/main...$RAMA"
    else
      echo ""
      echo "Commit local listo. Cuando quieras subir:"
      echo "  git push -u origin $RAMA"
    fi
    ;;
  3)
    init_repo
    commit_persona_3
    RAMA="feature/reporte3-prediccion"
    if confirm_push; then
      git push -u origin "$RAMA"
      echo ""
      echo "✓ Push hecho. Abrí Pull Request:"
      echo "  https://github.com/AleMicky/citas_medicas/compare/main...$RAMA"
    else
      echo ""
      echo "Commit local listo. Cuando quieras subir:"
      echo "  git push -u origin $RAMA"
    fi
    ;;
esac

echo ""
echo "Recordá: NO subir .env ni venv/ (están en .gitignore)."
echo ""
