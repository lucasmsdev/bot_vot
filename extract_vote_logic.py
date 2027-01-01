#!/usr/bin/env python3
import requests
import re

print("🔍 Extraindo lógica de votação de app.js...\n")

try:
    r = requests.get('https://hippo.metrorichmondzoo.com/app.js', timeout=10)
    content = r.text

    # Procurar por funções que envolvem votação
    print("=" * 70)
    print("BUSCANDO: função que envia voto")
    print("=" * 70)

    # Procurar por fetch ou POST
    fetch_matches = re.finditer(r'fetch\([^)]*\)', content)
    for match in fetch_matches:
        start = max(0, match.start() - 200)
        end = min(len(content), match.end() + 200)
        print(f"\n✅ Encontrado fetch:")
        print(content[start:end])
        print("-" * 70)

    # Procurar por submit
    submit_matches = re.finditer(r'submit|\.post\(', content, re.IGNORECASE)
    for i, match in enumerate(submit_matches):
        if i > 5:  # Limitar a 5 matches
            break
        start = max(0, match.start() - 200)
        end = min(len(content), match.end() + 200)
        print(f"\n✅ Encontrado submit/post:")
        print(content[start:end])
        print("-" * 70)

    # Procurar por endpoint URL
    print("\n" + "=" * 70)
    print("BUSCANDO: endpoints/URLs")
    print("=" * 70)
    urls = re.findall(r"['\"](?:/api/|/vote|/ballot|/submit)[^'\"]*['\"]", content)
    for url in set(urls):
        print(f"  • {url}")

except Exception as e:
    print(f"❌ Erro: {e}")
    import traceback
    traceback.print_exc()
