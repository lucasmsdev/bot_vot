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
    await page.sleep(3)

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

    for i in range(100):  # Teste com 100 primeiro
        try:
            # Debug: Verificar o que está na página
            print(f"\n🗳️  Voto #{i+1}")

            # 1. CLICAR EM COSMO
            print("  1️⃣  Procurando Cosmo...")
            cosmo_encontrado = await page.evaluate("""
                let cosmo = document.querySelector('input[value="cosmo"]');
                console.log('Cosmo:', cosmo);
                if (cosmo) {
                    cosmo.click();
                    console.log('Cosmo clicado!');
                    return true;
                }
                return false;
            """)

            if cosmo_encontrado:
                print("     ✅ Cosmo clicado!")
            else:
                print("     ❌ Cosmo NÃO encontrado!")
                erros += 1
                await page.sleep(5)
                continue

            await page.sleep(5)

            # 2. CLICAR EM SUBMIT
            print("  2️⃣  Procurando Submit...")
            submit_clicado = await page.evaluate("""
                let btn = document.querySelector('button.go');
                console.log('Button:', btn);
                if (btn) {
                    btn.disabled = false;
                    btn.click();
                    console.log('Submit clicado!');
                    return true;
                }
                return false;
            """)

            if submit_clicado:
                print("     ✅ Submit clicado!")
                sucesso += 1
            else:
                print("     ❌ Submit NÃO encontrado!")
                erros += 1

            await page.sleep(5)

        except Exception as e:
            print(f"     ❌ ERRO: {e}")
            erros += 1
            await page.sleep(5)

    print(f"""
════════════════════════════════════════════════════════════════════
TESTE COMPLETO!
════════════════════════════════════════════════════════════════════
Cosmo: {sucesso:,} votos

Status:
  ✅ Sucesso:  {sucesso:,}
  ❌ Erros:    {erros:,}
════════════════════════════════════════════════════════════════════
""")

asyncio.run(votar())
