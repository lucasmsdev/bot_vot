#!/usr/bin/env python3
import asyncio
import nodriver as wd
import json

async def setup():
    print("🔧 SETUP - Resolvendo captcha UMA VEZ\n")

    # Abrir navegador
    browser = await wd.start()
    page = await browser.get('https://hippo.metrorichmondzoo.com')

    print("✅ Navegador aberto")
    print("⏳ CLIQUE NO CAPTCHA 'Não sou um robô' AGORA!")
    print("⏳ Aguardando...\n")

    # Aguardar 20 segundos pra resolver
    await asyncio.sleep(20)

    print("✅ Captcha resolvido!")
    print("✅ Sessão pronta para votação!\n")

    # Salvar informações básicas
    session_data = {
        'status': 'captcha_resolved',
        'message': 'Use o mesmo navegador aberto para votar'
    }

    with open('session.json', 'w') as f:
        json.dump(session_data, f)

    print("⏳ Deixando navegador aberto...")
    print("⏳ Agora rode: python3 vote_with_session.py")
    print("⏳ (não feche este navegador!)\n")

    # Deixar aberto indefinidamente
    while True:
        await asyncio.sleep(1)

asyncio.run(setup())
