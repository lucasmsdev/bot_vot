#!/usr/bin/env python3
import asyncio
import nodriver as wd
import json
import random
from datetime import datetime

class VotadorSession:
    def __init__(self):
        self.votos_cosmo = 0
        self.erros = 0
        self.sucesso = 0

        # Carregar sessão
        try:
            with open('session.json', 'r') as f:
                self.session_data = json.load(f)
                print(f"✅ Sessão carregada!")
        except FileNotFoundError:
            print("❌ session.json não encontrado! Rode setup_session.py primeiro!")
            exit(1)

    async def votar(self, browser):
        try:
            page = await browser.get('https://hippo.metrorichmondzoo.com')
            await page.sleep(random.uniform(0.5, 1.5))

            # Clicar em Cosmo
            await page.find('input[value="cosmo"]', singles=True)
            radio = await page.find('input[value="cosmo"]')
            if radio:
                await radio.click()

            # Aguardar e clicar enviar
            await page.sleep(random.uniform(0.3, 0.8))
            button = await page.find('form.ballot button.go')
            if button:
                await button.click()
                await page.sleep(1)

                self.sucesso += 1
                self.votos_cosmo += 1
                return True
            else:
                self.erros += 1
                return False

        except Exception as e:
            self.erros += 1
            return False

    async def run(self, votos_total=20000):
        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║           HIPPO VOTE - NODRIVER (20K VOTOS + SESSÃO)              ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Votos: {votos_total:,}
  Método: nodriver + sessão salva
  Velocidade: ~60-100 votos/minuto

⚡ INICIANDO...
""")

        browser = await wd.start()
        inicio = datetime.now()

        for i in range(votos_total):
            await self.votar(browser)

            if (i + 1) % 100 == 0:
                print(f"✅ {i+1:,} votos | Cosmo: {self.votos_cosmo} | Erros: {self.erros}")

        duracao = (datetime.now() - inicio).total_seconds()

        await browser.stop()

        print(f"""
════════════════════════════════════════════════════════════════════
RESULTADO FINAL
════════════════════════════════════════════════════════════════════
Cosmo: {self.votos_cosmo:,} votos

Status:
  ✅ Sucesso:  {self.sucesso:,}
  ❌ Erros:    {self.erros}
────────────────────────────────────────────────────────────────────
Total:    {self.sucesso + self.erros:,} em {duracao/60:.1f} minutos
Taxa:     {(self.sucesso + self.erros)/duracao:.2f} votos/segundo
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = VotadorSession()
    await votador.run(votos_total=20000)

asyncio.run(main())
