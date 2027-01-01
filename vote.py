#!/usr/bin/env python3
import asyncio
import random
import glob
import platform
import json
from datetime import datetime
from collections import defaultdict
from playwright.async_api import async_playwright

class Votador:
    def __init__(self, workers=24):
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
            print(f"⚠️ Aviso: config.json não encontrado ou inválido: {e}")
            self.finalistas = ['Cosmo', 'Pip']

    async def votar(self, finalista):
        async with self.semaphore:
            try:
                # Reutilizar browser compartilhado - criar apenas contexto + página
                context = await self.browser.new_context()
                page = await context.new_page()

                await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=5000)
                await page.wait_for_timeout(50)

                finalista_lower = finalista.lower()
                radio = await page.query_selector(f'input[type="radio"][name="finalist"][value="{finalista_lower}"]')

                if radio:
                    await radio.check()
                    await page.wait_for_timeout(300)

                    button = await page.query_selector('form.ballot button.go')
                    if button:
                        await button.click()
                        await page.wait_for_timeout(500)

                        async with self.lock:
                            self.stats['sucesso'] += 1
                            self.stats_por_finalista[finalista] += 1
                            self.voto_count += 1
                            voto_num = self.voto_count

                        if voto_num % 10 == 0:
                            print(f"✅ {voto_num:,} | C:{self.stats_por_finalista['Cosmo']} P:{self.stats_por_finalista['Pip']}")
                        await context.close()
                        return True

                async with self.lock:
                    self.stats['erro'] += 1
                    self.voto_count += 1

                await context.close()
                return False

            except Exception as e:
                try:
                    await context.close()
                except:
                    pass
                async with self.lock:
                    self.stats['timeout'] += 1
                    self.voto_count += 1
                    if self.voto_count % 50 == 0:
                        print(f"❌ Erros: {self.stats['timeout']}")
                return False

    async def run(self, finalistas=None, votos_cada=5000):
        if finalistas is None:
            finalistas = self.finalistas
        
        total = len(finalistas) * votos_cada

        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║           HIPPO VOTE - ULTRA TURBO (BROWSER COMPARTILHADO)        ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Finalistas: {finalistas}
  Votos por finalista: {votos_cada:,}
  Total: {total:,} votos
  Workers: {self.workers}
  Duração: ~5-7 minutos (browser reutilizado)
  Velocidade: ~{total/6:.0f} votos/minuto

⚡⚡⚡ INICIANDO ULTRA TURBO...
""")

        # Criar browser UMA VEZ
        self.playwright_instance = await async_playwright().start()
        self.browser = await self.playwright_instance.chromium.launch(headless=True, executable_path=self.executable)

        self.stats = defaultdict(int)
        inicio = datetime.now()
        tarefas = []

        for finalista in finalistas:
            for _ in range(votos_cada):
                tarefas.append(self.votar(finalista))

        random.shuffle(tarefas)

        for i, tarefa in enumerate(tarefas, 1):
            await tarefa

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
Taxa:     {sum(self.stats.values())/duracao:.2f} votos/segundo
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = Votador(workers=24)
    await votador.run(['Cosmo', 'Pip'], votos_cada=5000)

if __name__ == "__main__":
    asyncio.run(main())
