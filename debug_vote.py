#!/usr/bin/env python3
import asyncio
import random
import glob
import platform
from playwright.async_api import async_playwright

async def test_vote():
    executable = None
    system = platform.system()
    if system == "Windows":
        candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
        if candidates:
            executable = candidates[0]
    elif system == "Linux":
        candidates = glob.glob('/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux*/chrome-headless-shell')
        if candidates:
            executable = candidates[0]

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, executable_path=executable)
            context = await browser.new_context()
            page = await context.new_page()

            print("1. Navegando para o site...")
            await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=10000)
            print("   ✓ Site carregado")

            await page.wait_for_timeout(random.uniform(1500, 2500))
            print("   ✓ Aguardei carregamento")

            print("2. Procurando radio button de Cosmo...")
            radio = await page.query_selector('input[type="radio"][name="finalist"][value="cosmo"]')
            print(f"   Radio encontrado: {radio is not None}")

            if radio:
                print("3. Selecionando Cosmo...")
                await radio.check()
                print("   ✓ Radio selecionado")

                await page.wait_for_timeout(500)

                print("4. Procurando botão de submit...")
                button = await page.query_selector('form.ballot button.go')
                print(f"   Botão encontrado: {button is not None}")

                if button:
                    print("5. Clicando botão...")
                    await button.click()
                    await page.wait_for_timeout(800)
                    print("   ✓ Voto registrado!")
                else:
                    print("   ✗ Botão não encontrado")
            else:
                print("   ✗ Radio button não encontrado")

                # Debug: mostrar todos os inputs
                print("\n   Inputs no formulário:")
                inputs = await page.query_selector_all('input[type="radio"]')
                for i, inp in enumerate(inputs):
                    name = await inp.evaluate('el => el.getAttribute("name")')
                    value = await inp.evaluate('el => el.getAttribute("value")')
                    print(f"     {i}: name={name}, value={value}")

            await context.close()
            await browser.close()

    except Exception as e:
        print(f"❌ ERRO: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(test_vote())
