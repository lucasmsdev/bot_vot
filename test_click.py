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
    await page.sleep(2)

    print('🖱️ Clicando em Submit via JavaScript...')
    await page.evaluate("""
        document.querySelector('button.go').click();
    """)
    await page.sleep(3)

    print('✅ Pronto!')
    browser.stop()

asyncio.run(test())
