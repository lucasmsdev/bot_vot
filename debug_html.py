#!/usr/bin/env python3
import asyncio
import glob
from playwright.async_api import async_playwright

async def debug():
    executable = None
    candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
    if candidates:
        executable = candidates[0]

    print("Inspecionando estrutura HTML...\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, executable_path=executable)
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=15000)
        await page.wait_for_timeout(3000)

        print("="*70)
        print("RADIO BUTTONS ENCONTRADOS:")
        print("="*70)
        radios = await page.query_selector_all('input[type="radio"]')
        for i, radio in enumerate(radios):
            html = await radio.evaluate('el => el.outerHTML')
            label_html = await radio.evaluate('el => el.closest("label") ? el.closest("label").outerHTML.substring(0, 200) : "SEM LABEL"')
            print(f"\n{i}. Radio:")
            print(f"   {html[:150]}")
            print(f"   Label: {label_html}")

        print("\n" + "="*70)
        print("BOTÕES ENCONTRADOS:")
        print("="*70)
        buttons = await page.query_selector_all('button')
        for i, btn in enumerate(buttons[:5]):
            html = await btn.evaluate('el => el.outerHTML')
            print(f"\n{i}. Button:")
            print(f"   {html[:150]}")

        print("\n" + "="*70)
        print("DIVS COM 'Cosmo' ou 'Pip':")
        print("="*70)
        body = await page.query_selector('body')
        html = await body.inner_html()

        lines = html.split('\n')
        for i, line in enumerate(lines):
            if 'Cosmo' in line or 'Pip' in line:
                print(f"Linha {i}: {line[:120]}")

        print("\n" + "="*70)
        print("Inspecione manualmente no navegador")
        print("Procure pelos botões de Cosmo/Pip e note:")
        print("  - Se são <input>, <button>, ou <div>")
        print("  - Qual o class, id, ou data-* attribute")
        print("  - Como estão estruturados")
        print("="*70)

        await page.wait_for_timeout(60000)
        await context.close()
        await browser.close()

asyncio.run(debug())
