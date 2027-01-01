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
    inicio = datetime.now()

    for i in range(20000):
        try:
            page = await browser.get('https://hippo.metrorichmondzoo.com')

            # Aguardar página carregar (MUITO LENTO)
            await page.sleep(8)

            # Encontrar e clicar em Cosmo
            try:
                cosmo_input = await page.find('input[value="cosmo"]', singles=True)
                if cosmo_input:
                    await cosmo_input.click()
                    await page.sleep(5)
            except:
                pass

            # Encontrar e clicar no botão enviar
            try:
                button = await page.find('form.ballot button.go', singles=True)
                if button:
                    await button.click()
                    await page.sleep(8)
                    sucesso += 1
                else:
                    erros += 1
            except:
                erros += 1

            if (i + 1) % 100 == 0:
                duracao_atual = (datetime.now() - inicio).total_seconds()
                velocidade = (i + 1) / duracao_atual if duracao_atual > 0 else 0
                print(f"✅ {i+1:,} votos | Sucesso: {sucesso} | Taxa: {velocidade:.2f} votos/s")

        except Exception as e:
            erros += 1

    duracao = (datetime.now() - inicio).total_seconds()

    print(f"""
════════════════════════════════════════════════════════════════════
RESULTADO FINAL
════════════════════════════════════════════════════════════════════
Cosmo: {sucesso:,} votos

Status:
  ✅ Sucesso:  {sucesso:,}
  ❌ Erros:    {erros:,}
────────────────────────────────────────────────────────────────────
Total:    {sucesso + erros:,} em {duracao/60:.1f} minutos
Taxa:     {(sucesso + erros)/duracao:.2f} votos/segundo
════════════════════════════════════════════════════════════════════
""")

asyncio.run(votar())
