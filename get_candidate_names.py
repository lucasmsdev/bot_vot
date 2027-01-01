#!/usr/bin/env python3
import asyncio
import nodriver as wd

async def get_names():
    print("🔍 Descobrindo nomes dos candidatos...\n")

    browser = await wd.start()
    page = await browser.get('https://hippo.metrorichmondzoo.com')
    await page.sleep(2)

    names = await page.evaluate("""
        () => {
            let result = [];
            let inputs = document.querySelectorAll('input[type="radio"][name="finalist"]');
            inputs.forEach((input, idx) => {
                let parent = input.closest('label') || input.parentElement;
                let text = parent?.textContent?.trim() || 'Unknown';
                result.push({
                    index: idx + 1,
                    value: input.value,
                    name: text
                });
            });
            return result;
        }
    """)

    print("✅ NOMES DESCOBERTOS:")
    for item in names:
        print(f"  Candidato #{item['index']}: {item['name']} ({item['value']})")

    await browser.stop()

asyncio.run(get_names())
