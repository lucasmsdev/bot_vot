#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import json

print("🔍 Baixando lista de proxies gratuitos...\n")

try:
    # Fonte: free-proxy-list.net
    url = 'https://free-proxy-list.net/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    r = requests.get(url, headers=headers, timeout=10)
    soup = BeautifulSoup(r.text, 'html.parser')

    proxies = []
    table = soup.find('table', {'class': 'table-striped'})

    if table:
        rows = table.find_all('tr')[1:21]  # Primeiros 20 proxies
        for row in rows:
            cols = row.find_all('td')
            if cols:
                ip = cols[0].text.strip()
                port = cols[1].text.strip()
                # Remove :HTTPS ou :HTTP do final se existir
                port = port.split(':')[0] if ':' in port else port
                proxy = f"http://{ip}:{port}"
                proxies.append(proxy)
                print(f"✅ {proxy}")

    if proxies:
        with open('proxies.json', 'w') as f:
            json.dump(proxies, f, indent=2)
        print(f"\n✅ {len(proxies)} proxies salvos em proxies.json")
    else:
        print("❌ Nenhum proxy encontrado")

except Exception as e:
    print(f"❌ Erro: {e}")
    print("\nTentando fonte alternativa...")

    # Fallback: source alternativa
    try:
        r = requests.get('https://www.proxy-list.download/api/v1/get?type=http', timeout=10)
        if r.status_code == 200:
            data = r.json()
            proxies = [f"http://{p}" for p in data.get('LISTA', [])[:10]]

            if proxies:
                with open('proxies.json', 'w') as f:
                    json.dump(proxies, f, indent=2)
                print(f"✅ {len(proxies)} proxies salvos em proxies.json")
    except:
        print("❌ Impossível baixar proxies")
