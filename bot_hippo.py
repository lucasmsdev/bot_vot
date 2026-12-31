import requests
import time
import random
import string
from bs4 import BeautifulSoup
from itertools import cycle
from collections import defaultdict
import json
from datetime import datetime

class HippoStressTest:
    def __init__(self, base_url="https://hippo.metrorichmondzoo.com"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15'
        ]
        
        self.paises = {
            'China': 0.35, 'Hong Kong': 0.1, 'Taiwan': 0.08, 'Singapore': 0.08,
            'United States': 0.1, 'Brazil': 0.05, 'India': 0.05, 'United Kingdom': 0.05,
            'Canada': 0.03, 'Australia': 0.03, 'Japan': 0.03, 'Mexico': 0.02
        }
        
        self.cidades = {
            'China': ['Shanghai', 'Beijing', 'Chongqing', 'Guangzhou', 'Shenzhen', 'Hangzhou', 'Wuhan', 'Xi\'an', 'Nanjing', 'Shenyang', 'Chengdu', 'Tianjin'],
            'Hong Kong': ['Hong Kong', 'Kowloon'],
            'Taiwan': ['Taipei', 'Taichung', 'Kaohsiung', 'Tainan'],
            'Singapore': ['Singapore'],
            'United States': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Miami', 'San Francisco', 'Seattle', 'Boston', 'Atlanta'],
            'Brazil': ['São Paulo', 'Rio de Janeiro', 'Belo Horizonte', 'Salvador', 'Brasília', 'Fortaleza'],
            'India': ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata'],
            'United Kingdom': ['London', 'Manchester', 'Liverpool', 'Birmingham', 'Leeds'],
            'Canada': ['Toronto', 'Vancouver', 'Montreal', 'Calgary'],
            'Australia': ['Sydney', 'Melbourne', 'Brisbane', 'Perth'],
            'Japan': ['Tokyo', 'Osaka', 'Kyoto', 'Yokohama'],
            'Mexico': ['Mexico City', 'Guadalajara', 'Monterrey']
        }
        
        self.proxies = [
            'http://103.1.93.137:8080', 'http://119.8.89.173:8080', 'http://222.74.202.254:8080',
            'http://1.14.131.177:3128', 'http://103.168.164.26:8080', 'http://104.21.24.68:3128',
            'http://1.179.183.98:8080', 'http://202.153.46.234:8080', 'http://41.86.252.90:3128'
        ]
        
        self.ua_cycle = cycle(self.user_agents)
        self.stats = defaultdict(int)
        self.proxy_health = defaultdict(lambda: {'ok': 0, 'fail': 0})

    def gerar_email_fake(self):
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=random.randint(8, 15)))
        domains = ['gmail.com', 'outlook.com', 'yahoo.com', 'mail.com', 'protonmail.com', '163.com', 'qq.com', 'foxmail.com', 'hotmail.com', 'icloud.com']
        return f"{username}@{random.choice(domains)}"

    def escolher_pais(self):
        pais = random.choices(list(self.paises.keys()), weights=list(self.paises.values()), k=1)[0]
        return pais

    def escolher_cidade(self, pais):
        cidades = self.cidades.get(pais, ['Unknown'])
        return random.choice(cidades)

    def obter_csrf_token(self, session):
        try:
            response = session.get(self.base_url, timeout=12)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for attr in ['_token', 'csrf_token', 'token', 'form_token', 'authenticity_token']:
                csrf_input = soup.find('input', attrs={'name': attr})
                if csrf_input and csrf_input.get('value'):
                    return csrf_input.get('value')
            
            for attr in ['csrf-token', 'token']:
                csrf_meta = soup.find('meta', attrs={'name': attr})
                if csrf_meta and csrf_meta.get('content'):
                    return csrf_meta.get('content')
            
            return None
        except Exception as e:
            return None

    def enviar_voto(self, finalist_name, pais=None, cidade=None, tentativas_max=3):
        pais = pais or self.escolher_pais()
        cidade = cidade or self.escolher_cidade(pais)
        email = self.gerar_email_fake()
        
        for tentativa in range(tentativas_max):
            try:
                sess = requests.Session()
                ua = next(self.ua_cycle)
                sess.headers.update({
                    'User-Agent': ua,
                    'Accept': 'application/json, text/plain, */*',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Origin': self.base_url,
                    'Referer': self.base_url + '/',
                    'Connection': 'keep-alive',
                    'Sec-Fetch-Dest': 'empty',
                    'Sec-Fetch-Mode': 'cors',
                    'Sec-Fetch-Site': 'same-origin'
                })
                
                proxy = random.choice(self.proxies) if random.random() > 0.2 else None
                proxies_dict = {'http': proxy, 'https': proxy.replace('http://', 'https://')} if proxy else None
                
                csrf_token = self.obter_csrf_token(sess)
                
                payload = {
                    'name': finalist_name,
                    'country': pais,
                    'state': '',
                    'note': '',
                    'nickname': '',
                    'token': csrf_token or ''
                }
                
                resp = sess.post(
                    f"{self.base_url}/api/names",
                    json=payload,
                    proxies=proxies_dict,
                    timeout=15
                )
                
                if proxy:
                    if resp.status_code in [200, 201]:
                        self.proxy_health[proxy]['ok'] += 1
                    else:
                        self.proxy_health[proxy]['fail'] += 1
                
                if resp.status_code in [200, 201]:
                    self.stats['sucesso'] += 1
                    log_time = datetime.now().strftime('%H:%M:%S')
                    proxy_info = f"[{proxy.split('://')[-1] if proxy else 'Direct'}]" if proxy else '[Direct]'
                    print(f"[{log_time}] ✓ {finalist_name:20} | {email:30} | {pais:15} / {cidade:15} {proxy_info}")
                    return True
                elif resp.status_code == 429:
                    self.stats['rate_limited'] += 1
                    if tentativa < tentativas_max - 1:
                        wait = random.uniform(5, 15)
                        time.sleep(wait)
                        continue
                    return False
                else:
                    self.stats['falha'] += 1
                    if tentativa < tentativas_max - 1 and tentativa == 0:
                        time.sleep(random.uniform(2, 5))
                        continue
                    return False
                    
            except requests.exceptions.Timeout:
                self.stats['timeout'] += 1
                if tentativa < tentativas_max - 1:
                    time.sleep(random.uniform(3, 7))
                    continue
                return False
            except requests.exceptions.ConnectionError:
                self.stats['conexao'] += 1
                if tentativa < tentativas_max - 1:
                    time.sleep(random.uniform(5, 10))
                    continue
                return False
            except Exception as e:
                self.stats['erro'] += 1
                if tentativa < tentativas_max - 1:
                    time.sleep(random.uniform(2, 4))
                    continue
                return False
        
        return False

    def executar_campanha(self, finalistas, votos_por_finalista=10, delay_min=2, delay_max=12):
        total_votos = len(finalistas) * votos_por_finalista
        
        print(f"\n{'='*120}")
        print(f"TESTE DE CARGA - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*120}")
        print(f"Total: {total_votos} votos | Finalistas: {len(finalistas)} | Votos/finalista: {votos_por_finalista}")
        print(f"{'='*120}\n")
        
        inicio = time.time()
        
        try:
            for idx, finalista in enumerate(finalistas, 1):
                print(f"\n[{idx}/{len(finalistas)}] Campanha: {finalista}")
                
                for voto_num in range(1, votos_por_finalista + 1):
                    self.enviar_voto(finalista)
                    
                    if voto_num < votos_por_finalista:
                        delay = random.uniform(delay_min, delay_max)
                        time.sleep(delay)
        
        except KeyboardInterrupt:
            print("\n\nCancelado pelo usuário.")
        
        finally:
            duracao = time.time() - inicio
            
            print(f"\n\n{'='*120}")
            print(f"RESULTADO - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*120}")
            print(f"Sucesso:        {self.stats['sucesso']:6d}")
            print(f"Falhas:         {self.stats['falha']:6d}")
            print(f"Rate Limited:   {self.stats['rate_limited']:6d}")
            print(f"Timeout:        {self.stats['timeout']:6d}")
            print(f"Conexão:        {self.stats['conexao']:6d}")
            print(f"Erros:          {self.stats['erro']:6d}")
            print(f"{'─'*120}")
            total_tentativas = sum(self.stats.values())
            print(f"Total:          {total_tentativas:6d} em {duracao:.1f}s")
            print(f"Taxa:           {total_tentativas / duracao:.2f} votos/s")
            print(f"Taxa Sucesso:   {(self.stats['sucesso'] / total_tentativas * 100 if total_tentativas > 0 else 0):.1f}%")
            print(f"{'='*120}\n")
            
            if self.proxy_health:
                print(f"Saúde dos Proxies:")
                for proxy, health in sorted(self.proxy_health.items()):
                    total = health['ok'] + health['fail']
                    pct = (health['ok'] / total * 100) if total > 0 else 0
                    print(f"  {proxy:30} → {health['ok']:3d} ok, {health['fail']:3d} fail ({pct:.0f}%)")
                print()

if __name__ == "__main__":
    bot = HippoStressTest()
    
    finalistas = ["Figgy Jr.", "Hippo Harry", "Nile", "Pumbaa"]
    
    bot.executar_campanha(finalistas, votos_por_finalista=10, delay_min=2, delay_max=12)