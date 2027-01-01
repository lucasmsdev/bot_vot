#!/usr/bin/env python3
import asyncio
import json
from datetime import datetime
from playwright.async_api import async_playwright
import random

class VotadorPlaywright:
    def __init__(self):
        self.votos_cosmo = 0
        self.erros = 0
        self.sucesso = 0

        # Carregar proxies
        try:
            with open('proxies.json', 'r') as f:
                self.proxies = json.load(f)
                print(f"✅ {len(self.proxies)} proxies carregados")
        except:
            print("❌ proxies.json não encontrado! Rode: python3 get_proxies.py")
            self.proxies = []

    def get_proxy(self, index):
        """Retorna proxy no índice"""
        if not self.proxies:
            return None
        proxy = self.proxies[index % len(self.proxies)]
        return {"server": proxy}

    async def votar(self, playwright, proxy_idx):
        """Faz um voto usando Playwright com proxy"""
        try:
            proxy = self.get_proxy(proxy_idx)

            # Usar proxy se disponível
            browser = await playwright.chromium.launch(headless=True)
            context = await browser.new_context(proxy=proxy) if proxy else await browser.new_context()
            page = await context.new_page()

            # Navegar
            await page.goto('https://hippo.metrorichmondzoo.com', timeout=10000)
            await page.wait_for_load_state('domcontentloaded')

            # Clicar em Cosmo
            try:
                await page.click('input[value="cosmo"]')
                await page.wait_for_timeout(500)
            except:
                pass

            # Clicar enviar
            try:
                await page.click('form.ballot button.go')
                await page.wait_for_timeout(1000)
                self.sucesso += 1
                self.votos_cosmo += 1
            except:
                self.erros += 1

            await context.close()
            await browser.close()
            return True
        except Exception as e:
            self.erros += 1
            return False

    async def run(self, votos_total=100):
        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║        HIPPO VOTE - PLAYWRIGHT + PROXIES (Muda IP a cada voto)    ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Votos: {votos_total:,}
  Proxies: {len(self.proxies)}
  Método: Playwright + Rotação de Proxies
  Velocidade: ~20-40 votos/minuto

⚡ INICIANDO...
""")

        inicio = datetime.now()

        async with async_playwright() as playwright:
            for i in range(votos_total):
                proxy_idx = i % len(self.proxies) if self.proxies else 0

                await self.votar(playwright, proxy_idx)

                if (i + 1) % 20 == 0:
                    duracao = (datetime.now() - inicio).total_seconds()
                    velocidade = (i + 1) / duracao if duracao > 0 else 0
                    proxy_num = proxy_idx + 1 if self.proxies else 0
                    print(f"✅ {i+1:,} votos | Sucesso: {self.sucesso} | Taxa: {velocidade:.2f} votos/s | Proxy: {proxy_num}")

        duracao = (datetime.now() - inicio).total_seconds()

        print(f"""
════════════════════════════════════════════════════════════════════
RESULTADO FINAL
════════════════════════════════════════════════════════════════════
Cosmo: {self.votos_cosmo:,} votos

Status:
  ✅ Sucesso:  {self.sucesso:,}
  ❌ Erros:    {self.erros:,}
────────────────────────────────────────────────────────────────────
Total:    {self.sucesso + self.erros:,} em {duracao/60:.1f} minutos
Taxa:     {(self.sucesso + self.erros)/duracao:.2f} votos/segundo ({(self.sucesso + self.erros)/duracao*60:.0f} votos/minuto)
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = VotadorPlaywright()
    await votador.run(votos_total=100)

asyncio.run(main())
