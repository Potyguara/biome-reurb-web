#!/usr/bin/env bash
# Atualiza a demo com a versão mais recente da branch rebrand-amazonika.
# Não mexe na produção: só lê a branch pelo repositório de produção.
# O Git roda como "deploy", dono dos dois repositórios.
set -euo pipefail

PROD_REPO=/opt/biome-reurb/repository
DEMO_REPO=/opt/biome-reurb-demo/repository
BRANCH=rebrand-amazonika

sudo -u deploy git -C "$PROD_REPO" fetch -q origin "$BRANCH"
sudo -u deploy git -C "$DEMO_REPO" fetch -q "$PROD_REPO" "refs/remotes/origin/$BRANCH"
sudo -u deploy git -C "$DEMO_REPO" checkout -q -B "$BRANCH" FETCH_HEAD
echo "Demo em: $(git -C "$DEMO_REPO" log -1 --format='%h %s')"

PROD_NET=$(docker inspect biome_reurb_caddy -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' | awk '{print $1}')
export PROD_NET
docker compose -f "$DEMO_REPO/deploy/demo/compose.yaml" up -d --build backend frontend
echo "Pronto: https://reurb.amazonikaengenharia.com.br"
