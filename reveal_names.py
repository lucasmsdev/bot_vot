#!/usr/bin/env python3
import asyncio
import nodriver as wd

async def reveal():
    print("🔍 Tentando descobrir os nomes dos candidatos...\n")

    browser = await wd.start()
    page = await browser.get('https://hippo.metrorichmondzoo.com')

    await page.sleep(3)

    # Técnica 1: Procurar no HTML
    print("1️⃣ Procurando no HTML...")
    try:
        html = await page.content
        if 'Cosmo' in html:
            print("✅ 'Cosmo' encontrado no HTML!")
        if 'Pip' in html:
            print("✅ 'Pip' encontrado no HTML!")
    except:
        pass

    # Técnica 2: Injetar JavaScript pra ver dados
    print("\n2️⃣ Injetando JavaScript...")
    try:
        result = await page.evaluate("""
            () => {
                let data = {
                    window_keys: Object.keys(window).filter(k =>
                        k.toLowerCase().includes('vote') ||
                        k.toLowerCase().includes('candidate') ||
                        k.toLowerCase().includes('finalist')
                    ),
                    local_storage: {},
                    session_storage: {}
                };

                // LocalStorage
                for (let i = 0; i < localStorage.length; i++) {
                    let key = localStorage.key(i);
                    data.local_storage[key] = localStorage.getItem(key);
                }

                // SessionStorage
                for (let i = 0; i < sessionStorage.length; i++) {
                    let key = sessionStorage.key(i);
                    data.session_storage[key] = sessionStorage.getItem(key);
                }

                return data;
            }
        """)

        if result['window_keys']:
            print(f"✅ Encontradas chaves: {result['window_keys']}")

        if result['local_storage']:
            print(f"\n📦 LocalStorage:")
            for key, value in result['local_storage'].items():
                print(f"  {key}: {value[:100] if len(str(value)) > 100 else value}")

        if result['session_storage']:
            print(f"\n📦 SessionStorage:")
            for key, value in result['session_storage'].items():
                print(f"  {key}: {value[:100] if len(str(value)) > 100 else value}")
    except Exception as e:
        print(f"❌ Erro: {e}")

    # Técnica 3: Inspecionar elementos do formulário
    print("\n3️⃣ Inspecionando radio buttons...")
    try:
        radios = await page.evaluate("""
            () => {
                let inputs = document.querySelectorAll('input[type="radio"][name="finalist"]');
                let result = [];
                inputs.forEach(input => {
                    result.push({
                        value: input.value,
                        label: input.parentElement?.textContent || input.nextSibling?.textContent || 'N/A'
                    });
                });
                return result;
            }
        """)

        if radios:
            print("✅ Radio buttons encontrados:")
            for radio in radios:
                print(f"  Value: {radio['value']}, Label: {radio['label']}")
    except Exception as e:
        print(f"❌ Erro: {e}")

    # Técnica 4: Tentar acessar a API
    print("\n4️⃣ Tentando acessar API...")
    try:
        api_result = await page.evaluate("""
            async () => {
                try {
                    let response = await fetch('/api/public-vote');
                    let data = await response.json();
                    return data;
                } catch (e) {
                    return { error: e.message };
                }
            }
        """)
        print(f"✅ API Response: {api_result}")
    except:
        print("❌ API não acessível via evaluate")

    print("\n✅ Inspeção completa!")

    input("Pressione Enter pra fechar...")
    await browser.stop()

asyncio.run(reveal())
