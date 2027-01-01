#!/usr/bin/env python3
import asyncio
import random
import glob
import platform
from datetime import datetime
from collections import defaultdict
from playwright.async_api import async_playwright

class Votador:
    def __init__(self, workers=4):
        self.workers = workers
        self.semaphore = asyncio.Semaphore(workers)
        self.stats = defaultdict(int)
        self.lock = asyncio.Lock()
        self.executable = None

        system = platform.system()
        if system == "Windows":
            candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
            if candidates:
                self.executable = candidates[0]
        elif system == "Linux":
            candidates = glob.glob('/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux*/chrome-headless-shell')
            if candidates:
                self.executable = candidates[0]

    async def votar(self, finalista):
        async with self.semaphore:
            try:
                delay = random.uniform(2, 8)
                await asyncio.sleep(delay)

                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True, executable_path=self.executable)
                    context = await browser.new_context()
                    page = await context.new_page()

                    await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=10000)
                    await page.wait_for_timeout(random.uniform(1500, 2500))

                    finalista_lower = finalista.lower()
                    radio = await page.query_selector(f'input[type="radio"][name="finalist"][value="{finalista_lower}"]')

                    if radio:
                        await radio.check()
                        await page.wait_for_timeout(500)

                        button = await page.query_selector('form.ballot button.go')
                        if button:
                            await button.click()
                            await page.wait_for_timeout(800)

                            async with self.lock:
                                self.stats['sucesso'] += 1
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

    async def teste(self, finalistas):
        print("🧪 TESTE: 5 votos para verificar funcionamento...\n")

        for finalista in finalistas:
            for i in range(5):
                sucesso = await self.votar(finalista)
                if sucesso:
                    print(f"  ✓ {finalista} voto {i+1}")
                else:
                    print(f"  ✗ {finalista} voto {i+1} FALHOU")
                await asyncio.sleep(random.uniform(2, 4))

        total = self.stats['sucesso']
        print(f"\n{'='*70}")
        if total >= 8:
            print(f"✅ TESTE PASSOU: {total}/10 votos funcionaram")
            print("Continuando com os 5k votos...\n")
            return True
        else:
            print(f"❌ TESTE FALHOU: {total}/10 votos funcionaram")
            print("Abortando. Verifique o site.\n")
            return False

    async def run(self, finalistas, votos_cada):
        total = len(finalistas) * votos_cada

        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║                    HIPPO VOTE - 5K/DIA                            ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Finalistas: {finalistas}
  Votos/finalista/dia: {votos_cada:,}
  Total/dia: {total:,} votos
  Workers: {self.workers}
  ETA: ~2-3 horas

""")

        if not await self.teste(finalistas):
            return

        self.stats = defaultdict(int)
        inicio = datetime.now()
        tarefas = []

        for finalista in finalistas:
            for _ in range(votos_cada):
                tarefas.append(self.votar(finalista))

        random.shuffle(tarefas)

        for i, tarefa in enumerate(tarefas, 1):
            await tarefa
            if i % 500 == 0:
                print(f"  {i}/{total} votos ({self.stats['sucesso']} sucesso)")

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
    votador = Votador(workers=4)
    await votador.run(['Cosmo', 'Pip'], votos_cada=5000)

if __name__ == "__main__":
    asyncio.run(main())
