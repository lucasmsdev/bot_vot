#!/usr/bin/env python3
import asyncio
import nodriver as wd

async def votar_visivel():
    print("🔓 Abrindo navegador VISÍVEL...")
    print("⏳ Observe o navegador enquanto vota!\n")

    # Abrir navegador VISÍVEL
    browser = await wd.start()

    for i in range(10):  # Apenas 10 votos pra ver
        print(f"\n{'='*60}")
        print(f"🗳️  VOTO #{i+1}")
        print(f"{'='*60}")

        try:
            print("1️⃣  Navegando para site...")
            page = await browser.get('https://hippo.metrorichmondzoo.com')

            print("2️⃣  Esperando página carregar...")
            await page.sleep(4)

            print("3️⃣  Procurando botão Cosmo...")
            cosmo_input = await page.find('input[value="cosmo"]', singles=True)

            if cosmo_input:
                print("4️⃣  CLICANDO em Cosmo...")
                await cosmo_input.click()
                await page.sleep(3)

                print("5️⃣  Procurando botão Submit...")
                button = await page.find('form.ballot button.go', singles=True)

                if button:
                    print("6️⃣  CLICANDO Submit...")
                    await button.click()
                    print("7️⃣  Esperando processamento...")
                    await page.sleep(4)

                    print(f"✅ VOTO #{i+1} ENVIADO!")
                else:
                    print(f"❌ Botão Submit não encontrado!")
            else:
                print(f"❌ Cosmo não encontrado!")

        except Exception as e:
            print(f"❌ ERRO: {e}")

    print("\n" + "="*60)
    print("✅ TESTE CONCLUÍDO!")
    print("="*60)

    await browser.stop()

asyncio.run(votar_visivel())
