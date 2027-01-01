import asyncio
import random
import string
from datetime import datetime
from collections import defaultdict
from playwright.async_api import async_playwright, expect
import logging
import glob
import json
from nomes import gerar_nome_real_por_pais

logging.basicConfig(level=logging.WARNING)

class HippoVoterAdvanced:
    def __init__(self, base_url="https://hippo.metrorichmondzoo.com", headless=True, max_workers=4):
        self.base_url = base_url.rstrip('/')
        self.headless = headless
        self.max_workers = max_workers
        self.semaphore = asyncio.Semaphore(max_workers)

        self.paises = {
            'China': 0.35, 'Hong Kong': 0.1, 'Taiwan': 0.08, 'Singapore': 0.08,
            'United States': 0.1, 'Brazil': 0.05, 'India': 0.05, 'United Kingdom': 0.05,
            'Canada': 0.03, 'Australia': 0.03, 'Japan': 0.03, 'Mexico': 0.02
        }

        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15',
            'Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0'
        ]

        self.stats = defaultdict(int)
        self.lock = asyncio.Lock()
        self.start_time = None

    def gerar_email_fake(self, pais=None):
        try:
            with open('config.json') as f:
                config = json.load(f)
            usar_nomes = config.get('usar_nomes_reais', True)
        except:
            usar_nomes = True

        if usar_nomes and pais:
            nome_real = gerar_nome_real_por_pais(pais)
            username = nome_real.lower().replace(' ', '.').replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')
        else:
            username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=random.randint(8, 15)))

        domains = ['gmail.com', 'outlook.com', 'yahoo.com', 'mail.com', 'protonmail.com', '163.com', 'qq.com', 'foxmail.com']
        return f"{username}@{random.choice(domains)}"

    def escolher_pais(self):
        return random.choices(list(self.paises.keys()), weights=list(self.paises.values()), k=1)[0]

    async def resolver_turnstile(self, page, timeout=30):
        try:
            iframe = await page.query_selector('iframe[src*="challenges.cloudflare.com"]')
            if not iframe:
                return True

            for tentativa in range(timeout):
                try:
                    checkbox = await page.query_selector('input[type="checkbox"][name="cf-turnstile-response"]')
                    if checkbox:
                        checked = await checkbox.evaluate('el => el.checked')
                        if checked:
                            return True
                except:
                    pass

                button = await page.query_selector('button[data-callback="mytheme_onCaptchaSuccess"]')
                if button:
                    try:
                        await button.click(timeout=1000)
                    except:
                        pass

                try:
                    await page.click('.cf-button', timeout=1000)
                except:
                    pass

                await page.wait_for_timeout(500)

            return False
        except:
            return False

    async def votar(self, finalista, tentativa_atual=1, max_tentativas=3):
        async with self.semaphore:
            pais = self.escolher_pais()
            email = self.gerar_email_fake(pais)

            browser = None
            try:
                async with async_playwright() as p:
                    executable = None
                    candidates = glob.glob('/opt/pw-browsers/chromium*/chrome-headless-shell-linux64/chrome-headless-shell')
                    if candidates:
                        executable = candidates[0]
                    browser = await p.chromium.launch(headless=self.headless, executable_path=executable)
                    context = await browser.new_context(
                        user_agent=random.choice(self.user_agents),
                        viewport={'width': 1280, 'height': 720},
                        ignore_https_errors=True
                    )

                    page = await context.new_page()

                    await page.goto(self.base_url, wait_until='domcontentloaded', timeout=30000)
                    await page.wait_for_timeout(1000)

                    radio_buttons = await page.query_selector_all('input[type="radio"]')
                    target_radio = None

                    for radio in radio_buttons:
                        valor = await radio.get_attribute('value')
                        if valor and finalista.lower() in valor.lower():
                            target_radio = radio
                            break

                    if not target_radio and radio_buttons:
                        label_text = None
                        for radio in radio_buttons:
                            try:
                                label = await radio.evaluate('el => el.closest("label") ? el.closest("label").textContent.trim() : null')
                                if label and finalista.lower() in label.lower():
                                    target_radio = radio
                                    break
                            except:
                                pass

                    if not target_radio:
                        async with self.lock:
                            self.stats['finalista_nao_encontrado'] += 1
                        await context.close()
                        await browser.close()
                        return False

                    await target_radio.check()
                    await page.wait_for_timeout(500)

                    select = await page.query_selector('select')
                    if select:
                        try:
                            await select.select_option(pais)
                        except:
                            options = await select.query_selector_all('option')
                            for opt in options:
                                text = await opt.text_content()
                                if text and pais.lower() in text.lower():
                                    await opt.click()
                                    break

                    await page.wait_for_timeout(1000)

                    turnstile_resolvido = await self.resolver_turnstile(page)

                    button = await page.query_selector('button[type="submit"]')
                    if button:
                        try:
                            await button.click(timeout=5000)
                            await page.wait_for_timeout(2000)
                        except:
                            if tentativa_atual < max_tentativas:
                                await context.close()
                                await browser.close()
                                await asyncio.sleep(random.uniform(2, 5))
                                return await self.votar(finalista, tentativa_atual + 1, max_tentativas)
                            else:
                                async with self.lock:
                                    self.stats['falha_submit'] += 1
                                await context.close()
                                await browser.close()
                                return False

                    async with self.lock:
                        self.stats['sucesso'] += 1

                    timestamp = datetime.now().strftime('%H:%M:%S')
                    print(f"[{timestamp}] ✓ {finalista:15} | {email:30} | {pais:15}")

                    await context.close()
                    await browser.close()
                    return True

            except asyncio.TimeoutError:
                async with self.lock:
                    self.stats['timeout'] += 1
                if browser:
                    await browser.close()
                return False
            except Exception as e:
                async with self.lock:
                    self.stats['erro'] += 1
                if browser:
                    await browser.close()
                return False

    async def executar_campanha(self, finalistas, votos_por_finalista=5):
        total_votos = len(finalistas) * votos_por_finalista

        print(f"\n{'='*120}")
        print(f"TESTE DE CARGA COM BROWSER - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*120}")
        print(f"Total: {total_votos} votos | Finalistas: {len(finalistas)} | Votos/finalista: {votos_por_finalista}")
        print(f"Workers Paralelos: {self.max_workers}")
        print(f"{'='*120}\n")

        self.start_time = datetime.now()
        tarefas = []

        for finalista in finalistas:
            for _ in range(votos_por_finalista):
                tarefas.append(self.votar(finalista))

        try:
            await asyncio.gather(*tarefas, return_exceptions=True)
        except KeyboardInterrupt:
            print("\n\nCancelado pelo usuário.")

        duracao = (datetime.now() - self.start_time).total_seconds()

        print(f"\n\n{'='*120}")
        print(f"RESULTADO - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*120}")
        print(f"Sucesso:               {self.stats['sucesso']:6d}")
        print(f"Finalista Não Encontrado: {self.stats['finalista_nao_encontrado']:6d}")
        print(f"Falha no Submit:       {self.stats['falha_submit']:6d}")
        print(f"Timeout:               {self.stats['timeout']:6d}")
        print(f"Erros:                 {self.stats['erro']:6d}")
        print(f"{'─'*120}")
        total_tentativas = sum(self.stats.values())
        print(f"Total:                 {total_tentativas:6d} em {duracao:.1f}s")
        print(f"Taxa:                  {total_tentativas / duracao:.2f} votos/s")
        if total_tentativas > 0:
            print(f"Taxa Sucesso:          {(self.stats['sucesso'] / total_tentativas * 100):.1f}%")
        print(f"{'='*120}\n")

async def main():
    bot = HippoVoterAdvanced(headless=True, max_workers=4)

    finalistas = ["Moe", "Pip", "Cosmo", "Tater"]

    await bot.executar_campanha(finalistas, votos_por_finalista=3)

if __name__ == "__main__":
    asyncio.run(main())
