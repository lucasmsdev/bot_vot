#!/usr/bin/env python3
import asyncio
import random
import glob
from playwright.async_api import async_playwright

async def votar_uma_vez(finalista):
    executable = None
    candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
    if candidates:
        executable = candidates[0]

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, executable_path=executable)
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=15000)
        await page.wait_for_timeout(2000)

        try:
            radios = await page.query_selector_all('input[type="radio"]')

            alvo = None
            for radio in radios:
                label = await radio.evaluate('el => el.closest("label") ? el.closest("label").textContent : null')
                if label and finalista in label:
                    alvo = radio
                    break

            if alvo:
                await alvo.check()
                await page.wait_for_timeout(500)

                button = await page.query_selector('button[type="submit"]')
                if button:
                    await button.click()
                    await page.wait_for_timeout(1000)
                    print(f"✓ {finalista}")
                    return True
        except:
            pass

        await context.close()
        await browser.close()
        return False

async def main():
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                    HIPPO VOTE - SIMPLES                           ║
╚════════════════════════════════════════════════════════════════════╝
    """)

    finalistas = ['Cosmo', 'Pip']
    votos_cada = 5000
    total = len(finalistas) * votos_cada

    print(f"Total: {total} votos ({votos_cada} cada finalista)\n")

    sucesso = 0
    erro = 0

    for finalista in finalistas:
        print(f"\nVotando em: {finalista}")
        for i in range(1, votos_cada + 1):
            if await votar_uma_vez(finalista):
                sucesso += 1
            else:
                erro += 1

            if i % 100 == 0:
                print(f"  {i}/{votos_cada} ({sucesso} sucesso, {erro} erro)")

            await asyncio.sleep(random.uniform(0.5, 2))

    print(f"""

════════════════════════════════════════════════════════════════════
RESULTADO
════════════════════════════════════════════════════════════════════
Sucesso: {sucesso}
Erros:   {erro}
Total:   {sucesso + erro}
════════════════════════════════════════════════════════════════════
    """)

asyncio.run(main())
