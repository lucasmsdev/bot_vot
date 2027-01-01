#!/usr/bin/env python3
import asyncio
import json
import sys
import glob
from playwright.async_api import async_playwright

async def debug():
    try:
        with open('config.json') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("❌ config.json não encontrado")
        sys.exit(1)

    url = config['url']

    executable = None
    candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
    if candidates:
        executable = candidates[0]

    print(f"🔍 Abrindo {url} em modo VISUAL")
    print("(Veja o navegador e identifique os elementos)\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, executable_path=executable)
        page = await browser.new_page(viewport={'width': 1280, 'height': 720})

        await page.goto(url, wait_until='domcontentloaded', timeout=15000)
        await page.wait_for_timeout(3000)

        print("📋 Elementos encontrados:\n")

        print("Radio buttons:")
        radios = await page.query_selector_all('input[type="radio"]')
        for i, radio in enumerate(radios):
            try:
                value = await radio.get_attribute('value')
                name = await radio.get_attribute('name')
                label = await radio.evaluate('el => el.closest("label") ? el.closest("label").textContent.trim() : "sem label"')
                print(f"  {i}: value={value}, name={name}")
                print(f"     label: {label[:60]}\n")
            except:
                pass

        print("\nDivs com 'Cosmo' ou 'Pip':")
        divs = await page.query_selector_all('div')
        count = 0
        for div in divs:
            text = await div.text_content()
            if 'Cosmo' in text or 'Pip' in text:
                classes = await div.get_attribute('class')
                print(f"  <div class='{classes}'>{text[:80]}</div>\n")
                count += 1
                if count >= 5:
                    break

        print("\n✅ Browser está aberto. Inspecione a página manualmente.")
        print("Procure pelos elementos de votação (radio buttons de Cosmo/Pip)")
        print("Deixe aberto por 30 segundos para você examinar...\n")

        await page.wait_for_timeout(30000)
        await browser.close()

asyncio.run(debug())
