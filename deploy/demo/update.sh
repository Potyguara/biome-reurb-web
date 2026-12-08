#!/usr/bin/env bash
# Atualiza a demo com a versão mais recente da branch rebrand-amazonika.
# Não mexe na produção: só lê a branch pelo repositório de produção.
set -euo pipefail

export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'
PROD_REPO=/opt/biome-reurb/repository
DEMO_REPO=/opt/biome-reurb-demo/repository
BRANCH=rebrand-amazonika

sudo -u deploy git -C "$PROD_REPO" fetch -q origin "$BRANCH"
git -C "$DEMO_REPO" fetch -q "$PROD_REPO" "refs/remotes/origin/$BRANCH"
git -C "$DEMO_REPO" checkout -q -B "$BRANCH" FETCH_HEAD
echo "Demo em: $(git -C "$DEMO_REPO" log -1 --format='%h %s')"

PROD_NET=$(docker inspect biome_reurb_caddy -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' | awk '{print $1}')
export PROD_NET
docker compose -f "$DEMO_REPO/deploy/demo/compose.yaml" up -d --build backend frontend
echo "Pronto: https://reurb.amazonikaengenharia.com.br"
