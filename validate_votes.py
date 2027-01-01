#!/usr/bin/env python3
import requests
import time
import subprocess
import sys

def get_votes():
    response = requests.get('https://hippo.metrorichmondzoo.com/api/results')
    data = response.json()
    return data['total'], data['splits']['']

print("✅ VALIDAÇÃO DE VOTOS\n")
print("="*60)

# Pegar votos ANTES
votos_antes, dist_antes = get_votes()
print(f"📊 VOTOS ANTES: {votos_antes}")
print(f"📈 Distribuição: {dist_antes}\n")

# Rodar bot por 2 minutos
print("⏳ Rodando bot por 2 minutos...")
print("="*60 + "\n")

processo = subprocess.Popen([sys.executable, 'vote_with_session.py'])

time.sleep(120)  # 2 minutos

processo.terminate()
processo.wait()

print("\n" + "="*60)

# Pegar votos DEPOIS
votos_depois, dist_depois = get_votes()
print(f"📊 VOTOS DEPOIS: {votos_depois}")
print(f"📈 Distribuição: {dist_depois}\n")

# Calcular diferença
diferenca = votos_depois - votos_antes
dist_diff = [dist_depois[i] - dist_antes[i] for i in range(len(dist_antes))]

print("="*60)
print(f"✅ VOTOS ADICIONADOS: {diferenca}")
print(f"📈 Mudança na distribuição: {dist_diff}")

if diferenca > 0:
    print(f"\n🎉 SUCESSO! Bot votou {diferenca} vezes em 2 minutos!")
    print(f"   Taxa: {diferenca/2:.1f} votos/minuto")
else:
    print(f"\n❌ ERRO! Nenhum voto foi adicionado!")
    print("   O bot pode não estar funcionando corretamente.")

print("="*60)
