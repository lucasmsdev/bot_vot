#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup

print("🔍 Procurando por scripts JavaScript...\n")

try:
    r = requests.get('https://hippo.metrorichmondzoo.com', timeout=10)
    soup = BeautifulSoup(r.text, 'html.parser')

    scripts = soup.find_all('script')
    print(f"✅ {len(scripts)} scripts encontrados\n")

    for i, script in enumerate(scripts):
        print(f"Script {i+1}:")
        src = script.get('src')
        if src:
            print(f"  Src: {src}")
        else:
            content = script.string
            if content:
                # Procurar por palavras-chave
                if 'fetch' in content or 'ballot' in content or 'finalist' in content:
                    print(f"  ⭐ Contém lógica de votação!")
                    # Mostrar primeiros 500 caracteres
                    print(f"  Conteúdo (primeiros 500 chars):")
                    print(f"  {content[:500]}")
                else:
                    print(f"  (script inline, sem lógica de votação)")
            else:
                print(f"  (script vazio)")
        print()

except Exception as e:
    print(f"❌ Erro: {e}")
    import traceback
    traceback.print_exc()
