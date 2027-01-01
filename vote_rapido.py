#!/usr/bin/env python3
import asyncio
import random
import glob
from datetime import datetime
from collections import defaultdict
from playwright.async_api import async_playwright

class VotadorRapido:
    def __init__(self, workers=8):
        self.workers = workers
        self.semaphore = asyncio.Semaphore(workers)
        self.stats = defaultdict(int)
        self.lock = asyncio.Lock()
        self.executable = None

        candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
        if candidates:
            self.executable = candidates[0]

    async def votar(self, finalista):
        async with self.semaphore:
            try:
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True, executable_path=self.executable)
                    context = await browser.new_context()
                    page = await context.new_page()

                    await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=10000)
                    await page.wait_for_timeout(1000)

                    radios = await page.query_selector_all('input[type="radio"]')

                    alvo = None
                    for radio in radios:
                        label = await radio.evaluate('el => el.closest("label") ? el.closest("label").textContent : null')
                        if label and finalista in label:
                            alvo = radio
                            break

                    if alvo:
                        await alvo.check()
                        await page.wait_for_timeout(300)

                        button = await page.query_selector('button[type="submit"]')
                        if button:
                            await button.click()
                            await page.wait_for_timeout(500)

                            async with self.lock:
                                self.stats['sucesso'] += 1
                            print(f"✓ {finalista}", end=' ', flush=True)
                            return True

                    async with self.lock:
                        self.stats['erro'] += 1
                    return False

            except Exception as e:
                async with self.lock:
                    self.stats['timeout'] += 1
                return False
            finally:
                try:
                    await context.close()
                    await browser.close()
                except:
                    pass

    async def run(self, finalistas, votos_cada):
        total = len(finalistas) * votos_cada

        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║                    HIPPO VOTE - RÁPIDO                            ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Finalistas: {finalistas}
  Votos/finalista: {votos_cada:,}
  Total: {total:,} votos
  Workers: {self.workers}
  ETA: ~1 hora

Iniciando...
""")

        inicio = datetime.now()
        tarefas = []

        for finalista in finalistas:
            for _ in range(votos_cada):
                tarefas.append(self.votar(finalista))

        random.shuffle(tarefas)

        await asyncio.gather(*tarefas, return_exceptions=True)

        duracao = (datetime.now() - inicio).total_seconds()

        print(f"""

════════════════════════════════════════════════════════════════════
RESULTADO
════════════════════════════════════════════════════════════════════
Sucesso:  {self.stats['sucesso']:,}
Timeout:  {self.stats['timeout']}
Erros:    {self.stats['erro']}
────────────────────────────────────────────────────────────────────
Total:    {sum(self.stats.values()):,} em {duracao/60:.1f} minutos
Taxa:     {sum(self.stats.values())/duracao:.2f} votos/segundo
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = VotadorRapido(workers=8)
    await votador.run(['Cosmo', 'Pip'], votos_cada=10000)

if __name__ == "__main__":
    asyncio.run(main())
