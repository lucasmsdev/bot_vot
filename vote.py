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
    def __init__(self, workers=4):
        self.workers = workers
        self.semaphore = asyncio.Semaphore(workers)
        self.stats = defaultdict(int)
        self.stats_por_finalista = defaultdict(int)
        self.lock = asyncio.Lock()
        self.executable = None
        self.paises = {}
        self.finalistas = []
        self.voto_count = 0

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
                # Sem delay - máxima velocidade
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True, executable_path=self.executable)
                    context = await browser.new_context()
                    page = await context.new_page()

                    await page.goto('https://hippo.metrorichmondzoo.com', wait_until='domcontentloaded', timeout=5000)
                    await page.wait_for_timeout(100)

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
                                self.stats_por_finalista[finalista] += 1
                                self.voto_count += 1
                                voto_num = self.voto_count

                            # Print a cada 10 votos para diagnóstico
                            if voto_num % 10 == 0:
                                print(f"✅ {voto_num:,} votos | Cosmo: {self.stats_por_finalista['Cosmo']} | Pip: {self.stats_por_finalista['Pip']}")
                            return True

                    async with self.lock:
                        self.stats['erro'] += 1
                        self.voto_count += 1
                        if self.voto_count % 20 == 0:
                            print(f"⚠️ Erro encontrado (voto #{self.voto_count})")

                    return False

            except Exception as e:
                async with self.lock:
                    self.stats['timeout'] += 1
                    self.voto_count += 1
                    print(f"❌ ERRO (voto #{self.voto_count}): {str(e)[:100]}")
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

    def selecionar_local(self):
        """Seleciona um país/estado baseado nos pesos de config.json"""
        if not self.paises:
            return None

        # Usa random.choices com pesos para seleção proporcional
        locais = list(self.paises.keys())
        pesos = list(self.paises.values())
        return random.choices(locais, weights=pesos, k=1)[0]

    async def run(self, finalistas=None, votos_cada=5000):
        if finalistas is None:
            finalistas = self.finalistas

        total = len(finalistas) * votos_cada

        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║              HIPPO VOTE - TURBO (10 MINUTOS)                      ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Finalistas: {finalistas}
  Votos/finalista: {votos_cada:,}
  Total: {total:,} votos
  Workers: {self.workers} (TURBO MODE)
  Duração: ~10 minutos
  Velocidade: ~{total/10:.0f} votos/minuto ({total/600:.1f} votos/segundo)
  Locais configurados: {len(self.paises)} (de config.json)

⚡ RODANDO EM MODO TURBO...
""")
        print("⏳ Iniciando votação... (logs a cada 10 votos)")
        print("─" * 70)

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
                decorrido = (datetime.now() - inicio).total_seconds() / 60
                faltam = total - i
                taxa = i / decorrido if decorrido > 0 else 0
                eta_min = faltam / taxa if taxa > 0 else 0
                print(f"  {i:,}/{total:,} votos | {decorrido:.0f}min decorridos | ETA {eta_min:.0f}min")

        duracao = (datetime.now() - inicio).total_seconds()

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
Total:    {sum(self.stats.values()):,} em {duracao/60:.1f} minutos ({duracao/3600:.1f} horas)
Taxa:     {sum(self.stats.values())/duracao:.2f} votos/segundo ({(sum(self.stats.values())/duracao)*60:.0f} votos/minuto)
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = Votador(workers=24)
    await votador.run(['Cosmo', 'Pip'], votos_cada=5000)

if __name__ == "__main__":
    asyncio.run(main())
