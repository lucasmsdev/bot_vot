#!/usr/bin/env python3
import asyncio
import nodriver as wd
import os

async def votar():
    print(f"""
╔════════════════════════════════════════════════════════════════════╗
║           VOTAÇÃO - CONECTANDO AO NAVEGADOR ABERTO                ║
╚════════════════════════════════════════════════════════════════════╝

⏳ Conectando ao navegador do setup_captcha_open.py...
""")

    # LER a porta salva
    if not os.path.exists('browser_port.txt'):
        print("❌ browser_port.txt não encontrado!")
        print("⚠️  Rode setup_captcha_open.py PRIMEIRO!")
        return

    with open('browser_port.txt', 'r') as f:
        port = int(f.read().strip())

    print(f"✅ Conectado à PORTA: {port}\n")

    # Conectar ao navegador JÁ ABERTO
    browser = await wd.connect(f'localhost:{port}')

    # Pegar a página já aberta
    pages = await browser.pages
    if not pages:
        print("❌ Nenhuma página aberta!")
        return

    page = pages[0]

    sucesso = 0
    erros = 0

    for i in range(100):  # 100 votos pra testar
        print(f"\n{'='*60}")
        print(f"🗳️  VOTO #{i+1}")
        print(f"{'='*60}")

        try:
            # 1. CLICAR EM COSMO
            print("1️⃣  Clicando em Cosmo...")
            await page.evaluate("""
                document.querySelector('input[value="cosmo"]').click();
            """)
            print("   ✅ Cosmo clicado!")
            await page.sleep(5)

            # 2. CLICAR EM SUBMIT
            print("2️⃣  Clicando em Submit...")
            await page.evaluate("""
                let btn = document.querySelector('button.go');
                if (btn) {
                    btn.disabled = false;
                    btn.click();
                }
            """)
            print("   ✅ Submit clicado!")
            await page.sleep(5)

            sucesso += 1

        except Exception as e:
            print(f"   ❌ ERRO: {e}")
            erros += 1
            await page.sleep(5)

    print(f"""
════════════════════════════════════════════════════════════════════
RESULTADO FINAL
════════════════════════════════════════════════════════════════════
Votos: {sucesso:,}

Status:
  ✅ Sucesso:  {sucesso:,}
  ❌ Erros:    {erros:,}
════════════════════════════════════════════════════════════════════
""")

asyncio.run(votar())
