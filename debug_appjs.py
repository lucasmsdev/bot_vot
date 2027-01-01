#!/usr/bin/env python3
import requests

print("🔍 Baixando /app.js...\n")

try:
    r = requests.get('https://hippo.metrorichmondzoo.com/app.js', timeout=10)
    content = r.text

    print(f"✅ app.js encontrado ({len(content)} bytes)\n")
    print("Primeiros 2000 caracteres:\n")
    print("=" * 70)
    print(content[:2000])
    print("=" * 70)

    # Procurar por palavras-chave
    print("\n🔍 Palavras-chave encontradas:")
    keywords = ['fetch', 'post', 'ballot', 'finalist', 'vote', 'submit', 'form']
    for kw in keywords:
        count = content.lower().count(kw)
        if count > 0:
            print(f"  • '{kw}': {count} ocorrências")

except Exception as e:
    print(f"❌ Erro: {e}")
    import traceback
    traceback.print_exc()
