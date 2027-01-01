#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup

print("🔍 Inspecionando o formulário de votação...\n")

try:
    r = requests.get('https://hippo.metrorichmondzoo.com', timeout=10)
    soup = BeautifulSoup(r.text, 'html.parser')

    # Procurar por form
    form = soup.find('form')
    if form:
        print(f"✅ Form encontrado!")
        print(f"  Action: {form.get('action')}")
        print(f"  Method: {form.get('method')}")
        print(f"  Class: {form.get('class')}")
        print(f"\nInputs no formulário:")

        for inp in form.find_all('input'):
            print(f"  • name='{inp.get('name')}' | type='{inp.get('type')}' | value='{inp.get('value')}'")

        print(f"\nButtons:")
        for btn in form.find_all('button'):
            print(f"  • {btn.get('class')} | text: {btn.text}")
    else:
        print("❌ Form não encontrado")
        print("\nHTML da página:")
        print(r.text[:1000])

except Exception as e:
    print(f"❌ Erro: {e}")
