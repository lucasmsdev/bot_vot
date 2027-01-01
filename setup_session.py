#!/usr/bin/env python3
import asyncio
import nodriver as wd
import json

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

    print("🔍 Extraindo dados da sessão...")
    await asyncio.sleep(5)

    # Extrair local storage (mais confiável)
    local_storage = {}
    try:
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
        print(f"✅ LocalStorage: {len(local_storage)} itens")
    except Exception as e:
        print(f"⚠️ Erro ao extrair localStorage: {e}")

    # Extrair session storage
    session_storage = {}
    try:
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
        print(f"✅ SessionStorage: {len(session_storage)} itens")
    except Exception as e:
        print(f"⚠️ Erro ao extrair sessionStorage: {e}")

    # Obter URL atual (confirma que navegou)
    current_url = page.cur_url
    print(f"✅ URL atual: {current_url}")

    # Salvar tudo em JSON
    session_data = {
        'localStorage': local_storage,
        'sessionStorage': session_storage,
        'url': current_url,
        'timestamp': str(asyncio.get_event_loop().time())
    }

    with open('session.json', 'w', encoding='utf-8') as f:
        json.dump(session_data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Sessão salva em session.json!")

    await browser.stop()
    print("✅ Pronto! Agora rode: python3 vote_with_session.py")

asyncio.run(setup())
