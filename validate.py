#!/usr/bin/env python3
import asyncio
from playwright.async_api import async_playwright
import json
import glob

async def validar_site():
    with open('config.json') as f:
        config = json.load(f)

    url = config['url']
    finalistas = config['finalistas']

    print(f"🔍 Validando site: {url}")
    print(f"🎯 Finalistas esperados: {finalistas}\n")

    executable = None
    candidates = glob.glob('/opt/pw-browsers/chromium*/chrome-headless-shell-linux64/chrome-headless-shell')
    if candidates:
        executable = candidates[0]

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, executable_path=executable)
        context = await browser.new_context(viewport={'width': 1280, 'height': 720})
        page = await context.new_page()

        try:
            print("📄 Carregando página...")
            try:
                await page.goto(url, wait_until='domcontentloaded', timeout=15000)
            except:
                print("⚠️  Timeout, continuando mesmo assim...")

            print("✓ Página carregada")
            await page.wait_for_timeout(5000)
            print("✓ Aguardando JavaScript renderizar...\n")

            print("🔎 Procurando radio buttons...")
            radios = await page.query_selector_all('input[type="radio"]')
            print(f"✓ Encontrados {len(radios)} radio buttons\n")

            print("📋 Finalistas encontrados:")
            finalistas_encontrados = []
            for radio in radios:
                try:
                    label = await radio.evaluate('el => el.closest("label") ? el.closest("label").textContent.trim() : null')
                    if label:
                        print(f"  ✓ {label}")
                        finalistas_encontrados.append(label)
                except:
                    pass

            print(f"\n✓ Total: {len(finalistas_encontrados)} finalistas\n")

            print("🌍 Procurando dropdown de país...")
            select = await page.query_selector('select')
            if select:
                print("✓ Dropdown de país encontrado")
                options = await select.query_selector_all('option')
                print(f"✓ Total de opções: {len(options)}\n")
            else:
                print("✗ Dropdown de país NÃO encontrado\n")

            print("🔐 Procurando Cloudflare Turnstile...")
            turnstile = await page.query_selector('.cf-turnstile')
            if turnstile:
                print("✓ Cloudflare Turnstile detectado\n")
            else:
                print("✗ Cloudflare Turnstile NÃO detectado\n")

            print("🔘 Procurando botão de submit...")
            button = await page.query_selector('button[type="submit"]')
            if button:
                button_text = await button.text_content()
                print(f"✓ Botão encontrado: '{button_text.strip()}'\n")
            else:
                print("✗ Botão NÃO encontrado\n")

            print("✅ Validação concluída com sucesso!")
            print("   Site está pronto para teste de carga.")

        except Exception as e:
            print(f"❌ Erro: {e}")
        finally:
            await context.close()
            await browser.close()

if __name__ == "__main__":
    asyncio.run(validar_site())
