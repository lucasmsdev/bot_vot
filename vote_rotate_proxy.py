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

        # Carregar proxies
        try:
            with open('proxies.json', 'r') as f:
                self.proxies = json.load(f)
                print(f"✅ {len(self.proxies)} proxies carregados")
        except:
            print("❌ proxies.json não encontrado! Rode: python3 get_proxies.py")
            exit(1)

    async def run(self, votos_total=1000):
        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║        HIPPO VOTE - PROXY ROTATIVO (Muda IP a cada 10 votos)      ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Votos: {votos_total:,}
  Proxies: {len(self.proxies)}
  Estratégia: 1 browser + contextos reutilizáveis (sem abas extras!)

⚡ INICIANDO...
""")

        inicio = datetime.now()

        # Abrir 1 browser uma vez
        browser = await wd.start()

        for i in range(votos_total):
            proxy_idx = (i // 10) % len(self.proxies)
            proxy = self.proxies[proxy_idx]
            proxy_dict = {"server": proxy}

            try:
                # Criar contexto com proxy (não abre abas extras)
                context = await browser.new_context(proxy=proxy_dict)
                page = await context.new_page()

                await page.goto('https://hippo.metrorichmondzoo.com', timeout=8000)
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
                except:
                    self.erros += 1

                # Fechar contexto (não o browser!)
                await context.close()
            except Exception as e:
                self.erros += 1

            if (i + 1) % 10 == 0:
                duracao = (datetime.now() - inicio).total_seconds()
                velocidade = (i + 1) / duracao if duracao > 0 else 0
                proxy_num = proxy_idx + 1
                print(f"✅ {i+1:,} votos | Sucesso: {self.sucesso} | Taxa: {velocidade:.2f} votos/s | Proxy: {proxy_num}")

        await browser.stop()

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
Proxies:  {((votos_total - 1) // 10) + 1}/{len(self.proxies)} usados
════════════════════════════════════════════════════════════════════
""")

async def main():
    votador = VotadorRotativo()
    await votador.run(votos_total=1000)  # 1000 votos = ~100 mudanças de IP

asyncio.run(main())
