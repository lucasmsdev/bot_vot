#!/usr/bin/env python3
import asyncio
import nodriver as wd
import json
from datetime import datetime

class VotadorRotativo:
    def __init__(self):
        self.votos_cosmo = 0
        self.erros = 0
        self.sucesso = 0
        self.proxy_index = 0
        self.votos_por_proxy = {}

        # Carregar proxies
        try:
            with open('proxies.json', 'r') as f:
                self.proxies = json.load(f)
                print(f"✅ {len(self.proxies)} proxies carregados")
        except:
            print("❌ proxies.json não encontrado! Rode: python3 get_proxies.py")
            exit(1)

    def get_proxy(self):
        """Retorna próximo proxy"""
        if not self.proxies:
            return None
        proxy = self.proxies[self.proxy_index % len(self.proxies)]
        self.proxy_index += 1
        return {"server": proxy}

    async def votar(self, browser):
        try:
            page = await browser.get('https://hippo.metrorichmondzoo.com')
            await page.sleep(0.8)

            # Clicar em Cosmo
            try:
                cosmo = await page.find('input[value="cosmo"]', singles=True)
                if cosmo:
                    await cosmo.click()
                    await page.sleep(0.5)
            except:
                pass

            # Clicar enviar
            try:
                button = await page.find('form.ballot button.go', singles=True)
                if button:
                    await button.click()
                    await page.sleep(0.8)
                    self.sucesso += 1
                    self.votos_cosmo += 1
                    return True
            except:
                pass

            self.erros += 1
            return False
        except:
            self.erros += 1
            return False

    async def run(self, votos_total=1000):
        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║        HIPPO VOTE - PROXY ROTATIVO (Muda IP a cada 10 votos)      ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Votos: {votos_total:,}
  Proxies: {len(self.proxies)}
  Estratégia: Rotaciona proxy a cada 10 votos

⚡ INICIANDO...
""")

        inicio = datetime.now()
        proxy_atual = 0
        votos_no_proxy_atual = 0

        for i in range(votos_total):
            # A cada 10 votos, muda o browser (novo proxy)
            if votos_no_proxy_atual >= 10:
                print(f"\n🔄 Mudando para próximo proxy ({proxy_atual + 1})...\n")
                votos_no_proxy_atual = 0
                proxy_atual += 1

            # Abrir novo browser com novo proxy
            proxy = self.proxies[proxy_atual % len(self.proxies)]
            proxy_dict = {"server": proxy}

            try:
                browser = await wd.start()
                context = await browser.new_context(proxy=proxy_dict)
                page = await context.new_page()

                await page.goto('https://hippo.metrorichmondzoo.com')
                await page.sleep(0.8)

                # Clicar em Cosmo
                try:
                    cosmo = await page.find('input[value="cosmo"]', singles=True)
                    if cosmo:
                        await cosmo.click()
                        await page.sleep(0.5)
                except:
                    pass

                # Clicar enviar
                try:
                    button = await page.find('form.ballot button.go', singles=True)
                    if button:
                        await button.click()
                        await page.sleep(0.8)
                        self.sucesso += 1
                        self.votos_cosmo += 1
                        votos_no_proxy_atual += 1
                except:
                    self.erros += 1

                await context.close()
                await browser.stop()
            except Exception as e:
                self.erros += 1

            if (i + 1) % 10 == 0:
                duracao = (datetime.now() - inicio).total_seconds()
                velocidade = (i + 1) / duracao if duracao > 0 else 0
                print(f"✅ {i+1:,} votos | Sucesso: {self.sucesso} | Taxa: {velocidade:.2f} votos/s | Proxy: {proxy_atual + 1}")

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
Taxa:     {(self.sucesso + self.erros)/duracao:.2f} votos/segundo
Proxies:  {proxy_atual + 1}/{len(self.proxies)} usados
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = VotadorRotativo()
    await votador.run(votos_total=1000)  # 1000 votos = ~100 mudanças de IP

asyncio.run(main())
