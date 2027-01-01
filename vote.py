#!/usr/bin/env python3
import asyncio
import random
import glob
import platform
import json
from datetime import datetime
from collections import defaultdict
from playwright.async_api import async_playwright
import csv
import os

class Votador:
    def __init__(self, workers=8):
        self.workers = workers
        self.semaphore = asyncio.Semaphore(workers)
        self.stats = defaultdict(int)
        self.stats_por_finalista = defaultdict(int)
        self.lock = asyncio.Lock()
        self.executable = None
        self.paises = {}
        self.finalistas = []
        self.voto_count = 0
        self.browser = None
        self.playwright_instance = None

        # Logging de votos
        self.log_file = f"votos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'numero', 'finalista', 'status'])

        system = platform.system()
        if system == "Windows":
            candidates = glob.glob('C:\\Users\\*\\AppData\\Local\\ms-playwright\\chromium*\\chrome-headless-shell-win64\\chrome-headless-shell.exe')
            if candidates:
                self.executable = candidates[0]
        elif system == "Linux":
            candidates = glob.glob('/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux*/chrome-headless-shell')
            if candidates:
                self.executable = candidates[0]

        # Carregar config.json
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                self.paises = config.get('paises', {})
                self.finalistas = config.get('finalistas', ['Cosmo', 'Pip'])
        except Exception as e:
            print(f"⚠️ Config não encontrada: {e}")
            self.finalistas = ['Cosmo', 'Pip']

    async def votar(self, finalista):
        async with self.semaphore:
            context = None
            try:
                # Criar contexto + página (reutilizando browser)
                context = await self.browser.new_context()
                page = await context.new_page()

                # Navegar pra página
                await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=8000)

                # Aguardar o formulário aparecer
                await page.wait_for_selector('form.ballot', timeout=15000)

                # Selecionar o finalista
                finalista_lower = finalista.lower()
                await page.click(f'input[type="radio"][name="finalist"][value="{finalista_lower}"]')

                # Clicar no botão enviar
                button = await page.query_selector('form.ballot button.go')
                if button:
                    await button.click()
                    await page.wait_for_timeout(1000)

                    async with self.lock:
                        self.stats['sucesso'] += 1
                        self.stats_por_finalista[finalista] += 1
                        self.voto_count += 1

                        # Log do voto
                        with open(self.log_file, 'a', newline='', encoding='utf-8') as f:
                            writer = csv.writer(f)
                            writer.writerow([datetime.now().isoformat(), self.voto_count, finalista, 'sucesso'])

                        if self.voto_count % 20 == 0:
                            print(f"✅ {self.voto_count:,} | C:{self.stats_por_finalista['Cosmo']} P:{self.stats_por_finalista['Pip']}")

                    await context.close()
                    return True
                else:
                    async with self.lock:
                        self.stats['erro'] += 1
                    await context.close()
                    return False

            except asyncio.TimeoutError:
                async with self.lock:
                    self.stats['timeout'] += 1
                if context:
                    await context.close()
                return False
            except Exception as e:
                async with self.lock:
                    self.stats['erro'] += 1
                if context:
                    try:
                        await context.close()
                    except:
                        pass
                return False

    async def run(self, finalistas=None, votos_cada=5000):
        if finalistas is None:
            finalistas = self.finalistas

        total = len(finalistas) * votos_cada

        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║           HIPPO VOTE - PLAYWRIGHT OTIMIZADO                       ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Finalistas: {finalistas}
  Votos/finalista: {votos_cada:,}
  Total: {total:,} votos
  Workers: {self.workers}
  Duração: ~20-30 minutos (Playwright com captcha)
  Velocidade: ~{total/25:.0f} votos/minuto

⚡ INICIANDO... (Playwright resolve captcha automaticamente)
""")

        # Criar browser UMA VEZ
        self.playwright_instance = await async_playwright().start()
        self.browser = await self.playwright_instance.chromium.launch(headless=True, executable_path=self.executable)

        self.stats = defaultdict(int)
        inicio = datetime.now()
        tarefas = []

        # Criar todas as tarefas de votação
        for finalista in finalistas:
            for _ in range(votos_cada):
                tarefas.append(self.votar(finalista))

        random.shuffle(tarefas)

        print("⏳ Enviando votos...\n")

        # Executar tudo em paralelo
        await asyncio.gather(*tarefas)

        duracao = (datetime.now() - inicio).total_seconds()

        # Fechar browser
        await self.browser.close()
        await self.playwright_instance.stop()

        print(f"""
════════════════════════════════════════════════════════════════════
RESULTADO FINAL
════════════════════════════════════════════════════════════════════
Votos por Finalista:
  • Cosmo: {self.stats_por_finalista['Cosmo']:,}
  • Pip:   {self.stats_por_finalista['Pip']:,}

Status:
  ✅ Sucesso:  {self.stats['sucesso']:,}
  ⏱️  Timeout:  {self.stats['timeout']}
  ❌ Erros:    {self.stats['erro']}
────────────────────────────────────────────────────────────────────
Total:    {sum(self.stats.values()):,} em {duracao/60:.1f} minutos
Taxa:     {sum(self.stats.values())/duracao:.2f} votos/segundo ({(sum(self.stats.values())/duracao)*60:.0f} votos/minuto)
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = Votador(workers=8)
    await votador.run(['Cosmo', 'Pip'], votos_cada=5000)

if __name__ == "__main__":
    asyncio.run(main())
