#!/usr/bin/env python3
import asyncio
import nodriver as wd
import json
import os

async def setup():
    print("🔧 SETUP - Resolvendo captcha UMA VEZ\n")

    # Abrir navegador com nodriver
    browser = await wd.start()
    page = await browser.get('https://hippo.metrorichmondzoo.com')

    print("✅ Navegador aberto")
    print("⏳ CLIQUE NO CAPTCHA 'Não sou um robô' AGORA!")
    print("⏳ Depois eu vou salvar a sessão automaticamente...\n")

    # Aguardar o usuário resolver o captcha
    await asyncio.sleep(15)  # 15 segundos pra clicar

    print("🔍 Verificando se captcha foi resolvido...")
    await asyncio.sleep(5)

    # Extrair cookies
    cookies = await browser.get_cookies()

    # Extrair local storage
    local_storage = await page.evaluate("""
        () => {
            let ls = {};
            for (let i = 0; i < localStorage.length; i++) {
                let key = localStorage.key(i);
                ls[key] = localStorage.getItem(key);
            }
            return ls;
        }
    """)

    # Extrair session storage
    session_storage = await page.evaluate("""
        () => {
            let ss = {};
            for (let i = 0; i < sessionStorage.length; i++) {
                let key = sessionStorage.key(i);
                ss[key] = sessionStorage.getItem(key);
            }
            return ss;
        }
    """)

    # Salvar tudo em JSON
    session_data = {
        'cookies': cookies,
        'localStorage': local_storage,
        'sessionStorage': session_storage
    }

    with open('session.json', 'w') as f:
        json.dump(session_data, f, indent=2)

    print(f"✅ Sessão salva em session.json!")
    print(f"   Cookies: {len(cookies)}")
    print(f"   LocalStorage: {len(local_storage)}")
    print(f"   SessionStorage: {len(session_storage)}")

    await browser.stop()
    print("\n✅ Pronto! Agora rode: python3 vote_with_session.py")

asyncio.run(setup())
