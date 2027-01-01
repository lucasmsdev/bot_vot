#!/usr/bin/env python3
import asyncio
import nodriver as wd

async def setup():
    print("""
╔════════════════════════════════════════════════════════════════════╗
║               SETUP - AGUARDANDO CLIQUES                          ║
╚════════════════════════════════════════════════════════════════════╝

⏳ Aguardando você:
   1. Clicar no CAPTCHA (Turnstile)
   2. Clicar em COSMO
   3. Clicar em SUBMIT

🔍 LOG aparecerá aqui quando você clicar!
═════════════════════════════════════════════════════════════════════
""")

    browser = await wd.start()
    page = await browser.get('https://hippo.metrorichmondzoo.com')
    await page.sleep(2)

    # Injetar JS pra logar cliques
    await page.evaluate("""
        // Log quando captcha é clicado
        document.addEventListener('click', (e) => {
            if (e.target.closest('iframe[src*="turnstile"]') || e.target.closest('[data-testid="captcha"]')) {
                console.log('✅ CAPTCHA CLICADO!');
                document.title = '✅ CAPTCHA CLICADO - ' + new Date().toLocaleTimeString();
            }
            if (e.target.closest('input[value="cosmo"]')) {
                console.log('✅ COSMO CLICADO!');
                document.title = '✅ COSMO CLICADO - ' + new Date().toLocaleTimeString();
            }
            if (e.target.closest('button.go')) {
                console.log('✅ SUBMIT CLICADO!');
                document.title = '✅ SUBMIT CLICADO - ' + new Date().toLocaleTimeString();
            }
        });
    """)

    print("✅ Navegador aberto! Aguardando seus cliques...")
    print("📍 Observe o TÍTULO da janela - vai mudar quando clicar!\n")

    # Fica aberto indefinidamente
    await asyncio.sleep(99999)

asyncio.run(setup())
