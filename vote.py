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
    def __init__(self, workers=16):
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
        self.proxy_index = 0

        # Carregar proxies
        self.proxies = []
        try:
            with open('proxies.json', 'r') as f:
                self.proxies = json.load(f)
                print(f"✅ {len(self.proxies)} proxies carregados")
        except:
            print("⚠️ proxies.json não encontrado - rodando sem proxy")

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

    def get_proxy(self):
        """Retorna próximo proxy em rotação (formato Playwright)"""
        if not self.proxies:
            return None
        proxy_str = self.proxies[self.proxy_index % len(self.proxies)]
        self.proxy_index += 1
        # Formato correto: {"server": "http://ip:port"}
        return {"server": proxy_str}

    async def votar(self, finalista):
        async with self.semaphore:
            context = None
            try:
                # Criar contexto com proxy
                proxy_opts = self.get_proxy()
                context_opts = {'proxy': proxy_opts} if proxy_opts else {}

                context = await self.browser.new_context(**context_opts)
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

                        if self.voto_count % 50 == 0:
                            print(f"✅ {self.voto_count:,} votos para {finalista}")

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
║           HIPPO VOTE - COSMO TURBO (20K VOTOS)                    ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Finalista: {finalistas}
  Votos: {votos_cada:,}
  Workers: {self.workers}
  Duração: ~30-40 minutos
  Velocidade: ~{total/35:.0f} votos/minuto

⚡ INICIANDO... COSMO POWER!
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
Cosmo: {self.stats_por_finalista['Cosmo']:,} votos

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
    votador = Votador(workers=16)
    await votador.run(['Cosmo'], votos_cada=20000)

if __name__ == "__main__":
    asyncio.run(main())
