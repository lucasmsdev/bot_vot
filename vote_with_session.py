#!/usr/bin/env python3
import asyncio
import nodriver as wd
import random
from datetime import datetime

async def votar():
    print(f"""
╔════════════════════════════════════════════════════════════════════╗
║           HIPPO VOTE - NODRIVER (20K VOTOS)                       ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Votos: 20,000
  Método: nodriver (sem captcha, já resolvido)
  Velocidade: ~100-200 votos/minuto

⚡ INICIANDO...
""")

    # Conectar ao navegador existente
    browser = await wd.start()

    sucesso = 0
    erros = 0

    for i in range(20000):
        try:
            page = await browser.get('https://hippo.metrorichmondzoo.com')
            await page.sleep(random.uniform(0.2, 0.5))

            # Clicar em Cosmo
            try:
                # Encontrar e clicar no radio button
                await page.select('input[value="cosmo"]')
            except:
                pass

            await page.sleep(0.3)

            # Clicar enviar
            try:
                button = await page.select('form.ballot button.go')
                if button:
                    await button.click()
                    sucesso += 1
                else:
                    erros += 1
            except:
                erros += 1

            await page.sleep(0.5)

            if (i + 1) % 100 == 0:
                print(f"✅ {i+1:,} votos | Sucesso: {sucesso}")

        except Exception as e:
            erros += 1

    duracao = (datetime.now() - datetime.now()).total_seconds()

    print(f"""
════════════════════════════════════════════════════════════════════
RESULTADO FINAL
════════════════════════════════════════════════════════════════════
Cosmo: {sucesso:,} votos

Status:
  ✅ Sucesso:  {sucesso:,}
  ❌ Erros:    {erros:,}
════════════════════════════════════════════════════════════════════
""")

asyncio.run(votar())
