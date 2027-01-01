#!/usr/bin/env python3
import asyncio
import nodriver as wd

async def test():
    browser = await wd.start()
    page = await browser.get('https://hippo.metrorichmondzoo.com')
    await page.sleep(3)

    print('🖱️ Clicando em Cosmo via JavaScript...')
    await page.evaluate("""
        document.querySelector('input[value="cosmo"]').click();
    """)
    await page.sleep(4)

    print('🖱️ Procurando botão Submit...')
    resultado = await page.evaluate("""
        return {
            botao_encontrado: !!document.querySelector('button.go'),
            texto: document.querySelector('button.go')?.textContent
        };
    """)
    print(f'   Resultado: {resultado}')

    print('🖱️ Clicando em Submit via JavaScript...')
    await page.evaluate("""
        let btn = document.querySelector('button.go');
        if (btn) {
            btn.disabled = false;
            btn.click();
        }
    """)
    await page.sleep(3)

    print('✅ Pronto!')
    browser.stop()

asyncio.run(test())
