#!/usr/bin/env python3
import asyncio
import nodriver as wd

async def votar():
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                  BOT DE VOTAÇÃO FINAL - COSMO                     ║
╚════════════════════════════════════════════════════════════════════╝

⏳ PASSO 1: Abrindo navegador...
""")

    browser = await wd.start()
    page = await browser.get('https://hippo.metrorichmondzoo.com')
    await page.sleep(2)

    print("""
✅ Navegador aberto!

⏳ PASSO 2: Aguardando seu clique no CAPTCHA...
   - Clique no captcha (Turnstile)
   - Depois o bot vai começar a votar automaticamente!
   - Não feche o navegador!
═════════════════════════════════════════════════════════════════════
""")

    # Aguardar o usuário clicar no captcha (espera 60 segundos)
    print("⏳ Esperando... (60 segundos)\n")
    await page.sleep(60)

    print("""
════════════════════════════════════════════════════════════════════
✅ COMEÇANDO A VOTAR AGORA!
════════════════════════════════════════════════════════════════════
""")

    sucesso = 0
    erros = 0

    for i in range(20000):  # 20k votos!
        try:
            # 1. CLICAR EM COSMO
            await page.evaluate("""
                let cosmo = document.querySelector('input[value="cosmo"]');
                if (cosmo) {
                    cosmo.click();
                }
            """)
            await page.sleep(5)

            # 2. CLICAR EM SUBMIT
            await page.evaluate("""
                let btn = document.querySelector('button.go');
                if (btn) {
                    btn.disabled = false;
                    btn.click();
                }
            """)
            await page.sleep(5)

            sucesso += 1

            # Log a cada 100 votos
            if (i + 1) % 100 == 0:
                print(f"✅ {i+1:,} votos | Sucesso: {sucesso} | Taxa: ~{(i+1)/10:.1f} votos/minuto")

        except Exception as e:
            erros += 1
            await page.sleep(5)

    print(f"""
════════════════════════════════════════════════════════════════════
VOTAÇÃO COMPLETA!
════════════════════════════════════════════════════════════════════
Cosmo: {sucesso:,} votos

Status:
  ✅ Sucesso:  {sucesso:,}
  ❌ Erros:    {erros:,}
════════════════════════════════════════════════════════════════════

🎉 Agora rode: python3 check_results.py
   Pra ver quantos votos foram contabilizados!
════════════════════════════════════════════════════════════════════
""")

asyncio.run(votar())
