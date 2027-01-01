#!/usr/bin/env python3
import asyncio
from playwright.async_api import async_playwright

async def test():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print('1. Navegando...')
        await page.goto('https://hippo.metrorichmondzoo.com')

        print('2. Aguardando form...')
        await page.wait_for_selector('form.ballot', timeout=20000)

        print('3. Selecionando Cosmo...')
        await page.click('input[value="cosmo"]')
        await page.wait_for_timeout(500)

        print('4. Clicando enviar...')
        button = await page.query_selector('form.ballot button.go')
        if button:
            await button.click()
            print('✅ Voto enviado!')
            await page.wait_for_timeout(2000)
        else:
            print('❌ Button não encontrado!')

        input('Pressione Enter pra fechar...')
        await browser.close()

asyncio.run(test())
