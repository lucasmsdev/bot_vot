#!/usr/bin/env python3
import requests
import json

print("📊 VERIFICANDO RESULTADOS...\n")

response = requests.get('https://hippo.metrorichmondzoo.com/api/results')
data = response.json()

print(f"✅ Total de votos: {data['total']}")
print(f"📊 Distribuição global: {data['splits']['']}\n")

# Ordena as porcentagens
votes = sorted(enumerate(data['splits'][''], 1), key=lambda x: x[1], reverse=True)

print("🏆 RANKING:")
for pos, (idx, pct) in enumerate(votes, 1):
    print(f"{pos}º lugar: {pct}% (Candidato #{idx})")

print(f"\n📈 Round: {data['round']}")
print(f"🐘 Zoo: {data['zoo']}")
