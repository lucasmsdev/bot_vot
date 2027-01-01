#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup

print("🔍 Inspecionando formulário de votação...\n")

try:
    r = requests.get('https://hippo.metrorichmondzoo.com', timeout=10)
    soup = BeautifulSoup(r.text, 'html.parser')

    # Procurar por form de votação (class="ballot")
    form = soup.find('form', class_='ballot')
    if not form:
        print("❌ Form class='ballot' não encontrado")
        print("Procurando por qualquer form...")
        form = soup.find('form')

    if form:
        print(f"✅ Formulário encontrado!")
        print(f"  Action: {form.get('action', 'POST (default)')}")
        print(f"  Method: {form.get('method', 'POST (default)')}")
        print(f"  Class: {form.get('class')}")

        inputs = form.find_all('input')
        print(f"\nInputs ({len(inputs)} encontrados):")
        for inp in inputs:
            print(f"  • name='{inp.get('name')}' | type='{inp.get('type')}' | value='{inp.get('value')}'")

        # Procurar especificamente por radio buttons
        radios = form.find_all('input', type='radio')
        if radios:
            print(f"\nRadio buttons ({len(radios)} encontrados):")
            for radio in radios:
                print(f"  • name='{radio.get('name')}' | value='{radio.get('value')}'")

        buttons = form.find_all('button')
        if buttons:
            print(f"\nButtons:")
            for btn in buttons:
                print(f"  • class='{btn.get('class')}' | type='{btn.get('type')}' | text: {btn.text}")
    else:
        print("❌ Nenhum form encontrado!")
        print("\nTodas as forms na página:")
        for i, f in enumerate(soup.find_all('form')):
            print(f"  Form {i}: {f.get('class')}")

except Exception as e:
    print(f"❌ Erro: {e}")
    import traceback
    traceback.print_exc()
