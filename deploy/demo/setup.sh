#!/usr/bin/env bash
# Sobe a demo do Amazonika REURB em reurb.amazonikaengenharia.com.br.
# Não altera banco, containers nem código da produção. Única mudança fora
# da demo: acrescenta um bloco ao Caddyfile de produção (com backup) e
# recarrega o Caddy, que continua servindo biomereurb.com.br normalmente.
set -euo pipefail

DEMO=/opt/biome-reurb-demo
HERE="$(cd "$(dirname "$0")" && pwd)"
PROD_CADDYFILE=/opt/biome-reurb/deploy/Caddyfile
DOMAIN=reurb.amazonikaengenharia.com.br

PROD_NET=$(docker inspect biome_reurb_caddy -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' | awk '{print $1}')
export PROD_NET
echo "Rede do Caddy de produção: $PROD_NET"

mkdir -p "$DEMO/storage/documents" "$DEMO/storage/exports" "$DEMO/storage/geospatial" \
  "$DEMO/storage/imports" "$DEMO/storage/orthomosaics"

if [ ! -f "$DEMO/.env" ]; then
  DBPASS=$(openssl rand -hex 16)
  {
    echo "POSTGRES_DB=reurb_demo"
    echo "POSTGRES_USER=reurb_demo"
    echo "POSTGRES_PASSWORD=$DBPASS"
    echo "DATABASE_URL=postgresql+psycopg://reurb_demo:$DBPASS@reurb_demo_db:5432/reurb_demo"
    echo "SECRET_KEY=$(openssl rand -hex 32)"
    echo "APP_ENV=demo"
    echo "CORS_ORIGINS=https://$DOMAIN"
  } > "$DEMO/.env"
  chmod 600 "$DEMO/.env"
  echo "Criado $DEMO/.env"
fi

# O nome "db" também existe na rede da produção; a demo usa sempre o nome
# exclusivo do container para nunca tentar o banco de produção.
sed -i 's/@db:5432\//@reurb_demo_db:5432\//' "$DEMO/.env"

DC="docker compose -f $HERE/compose.yaml"

echo "== Banco da demo"
$DC up -d db
until [ "$(docker inspect -f '{{.State.Health.Status}}' reurb_demo_db)" = healthy ]; do sleep 2; done

if [ ! -f "$DEMO/.schema-ok" ]; then
  echo "== Copiando só a ESTRUTURA do banco de produção (nenhum dado)"
  PU=$(docker exec biome_reurb_db printenv POSTGRES_USER || true)
  PD=$(docker exec biome_reurb_db printenv POSTGRES_DB || true)
  [ -n "$PU" ] || PU=$(grep -E '^POSTGRES_USER=' /opt/biome-reurb/.env | cut -d= -f2- | tr -d '"' || true)
  [ -n "$PD" ] || PD=$(grep -E '^POSTGRES_DB=' /opt/biome-reurb/.env | cut -d= -f2- | tr -d '"' || true)
  PU=${PU:-postgres}; PD=${PD:-$PU}
  echo "Banco de produção (somente leitura da estrutura): $PD / usuário $PU"
  docker exec biome_reurb_db pg_dump -U "$PU" -d "$PD" --schema-only -n public --no-owner --no-privileges > "$DEMO/schema.sql"
  docker exec -i reurb_demo_db psql -q -U reurb_demo -d reurb_demo < "$DEMO/schema.sql" 2>&1 | grep -v 'already exists' || true
  touch "$DEMO/.schema-ok"
fi

echo "== Build e subida do backend e frontend da demo (alguns minutos)"
$DC up -d --build backend frontend
echo "Aguardando o backend da demo responder..."
for i in $(seq 1 60); do
  if docker exec reurb_demo_backend curl -sf http://localhost:8000/health > /dev/null 2>&1; then break; fi
  sleep 3
done
docker exec reurb_demo_backend curl -sf http://localhost:8000/health || { echo "ERRO: backend da demo não respondeu. Logs:"; docker logs --tail 40 reurb_demo_backend; exit 1; }
echo

echo "== Perfis, permissões e admin da demo"
$DC exec -T backend python -m app.scripts.seed_initial_data | grep -v -i senha || true
ADMIN_PASS="Demo-$(openssl rand -hex 4)"
$DC exec -T -e ADMIN_PASS="$ADMIN_PASS" backend python - <<'PY'
import os
from app.db.session import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
db = SessionLocal()
old = db.query(User).filter(User.email == "admin@biomereurb.com.br").first()
new = db.query(User).filter(User.email == "admin@amazonikaengenharia.com.br").first()
if old and new:
    # Rodada repetida: o seed recria o admin padrão; ele fica desativado.
    old.active = False
u = new or old
u.email = "admin@amazonikaengenharia.com.br"
u.name = "Administrador Amazonika"
u.password_hash = get_password_hash(os.environ["ADMIN_PASS"])
db.commit()
PY

echo "== Dados fictícios de demonstração"
$DC exec -T backend python -m app.scripts.seed_demo_data

echo "== Caddy: bloco do subdomínio da demo"
if ! grep -q '>>> reurb-demo' "$PROD_CADDYFILE"; then
  BACKUP="$PROD_CADDYFILE.bak-$(date +%Y%m%d%H%M%S)"
  cp -p "$PROD_CADDYFILE" "$BACKUP"
  # Acrescenta sem trocar o arquivo: o Caddy monta o arquivo, não a pasta.
  { echo; cat "$HERE/Caddyfile.demo"; } >> "$PROD_CADDYFILE"
  if ! docker exec biome_reurb_caddy caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile > /dev/null 2>&1; then
    echo "ERRO: Caddyfile inválido. Restaurando o backup e parando." >&2
    cat "$BACKUP" > "$PROD_CADDYFILE"
    exit 1
  fi
fi
docker exec biome_reurb_caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile

echo
echo "Demo no ar: https://$DOMAIN"
echo "Login: admin@amazonikaengenharia.com.br"
echo "Senha: $ADMIN_PASS   (anote, não fica salva)"
