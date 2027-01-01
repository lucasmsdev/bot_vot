#!/usr/bin/env python3
import requests
import json

print("🔓 Tentando acessar API diretamente...\n")

# Tentar vários endpoints
endpoints = [
    '/api/public-vote',
    '/api/vote',
    '/api/results',
    '/api/candidates',
    '/api/finalistas',
    '/api/stats',
    '/data.json',
    '/api/data',
]

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
}

for endpoint in endpoints:
    try:
        url = f'https://hippo.metrorichmondzoo.com{endpoint}'
        print(f"🔍 Tentando {url}...")

        response = requests.get(url, headers=headers, timeout=5)

        if response.status_code == 200:
            print(f"✅ Status 200!")
            try:
                data = response.json()
                print(f"📦 Resposta JSON:")
                print(json.dumps(data, indent=2)[:500])
            except:
                print(f"📄 Resposta texto:")
                print(response.text[:500])
        else:
            print(f"❌ Status {response.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")

    print()

# Tentar GET com parâmetros
print("\n🔐 Tentando com parâmetros...\n")

params_list = [
    {'round': '1'},
    {'round': 'current'},
    {'get': 'results'},
    {'get': 'candidates'},
]

for endpoint in ['/api/public-vote', '/api/results']:
    for params in params_list:
        try:
            url = f'https://hippo.metrorichmondzoo.com{endpoint}'
            print(f"🔍 {url} + {params}")

            response = requests.get(url, params=params, headers=headers, timeout=5)

            if response.status_code == 200:
                print(f"✅ Status 200!")
                try:
                    data = response.json()
                    print(json.dumps(data, indent=2)[:300])
                except:
                    print(response.text[:300])
            else:
                print(f"❌ Status {response.status_code}")
        except Exception as e:
            print(f"❌ Erro: {e}")

        print()
