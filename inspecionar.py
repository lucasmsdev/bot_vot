#!/usr/bin/env python3
import asyncio
import glob
from playwright.async_api import async_playwright

async def inspecionar():
    executable = None
    candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
    if candidates:
        executable = candidates[0]

    print("Abrindo site em modo VISUAL (30 segundos)...\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, executable_path=executable)
        page = await browser.new_page(viewport={'width': 1280, 'height': 720})

        await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=15000)
        await page.wait_for_timeout(2000)

        print("✅ Navegador aberto - examine a página")
        print("\nProcure:")
        print("  1. Os 4 botões de finalistas (Cosmo, Pip, Moe, Tater)")
        print("  2. Como são estruturados (radio, button, div, etc)")
        print("  3. Dropdown de país")
        print("  4. Botão de submit/vote\n")

        await page.wait_for_timeout(30000)
        await browser.close()
        print("\nFechado.")

asyncio.run(inspecionar())
