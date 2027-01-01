#!/usr/bin/env python3
import asyncio
import random
import json
from datetime import datetime
from collections import defaultdict
from aiohttp import ClientSession, TCPConnector

class Votador:
    def __init__(self, workers=64):
        self.workers = workers
        self.semaphore = asyncio.Semaphore(workers)
        self.stats = defaultdict(int)
        self.stats_por_finalista = defaultdict(int)
        self.lock = asyncio.Lock()
        self.paises = {}
        self.finalistas = []
        self.voto_count = 0
        self.session = None

        # Carregar config.json
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                self.paises = config.get('paises', {})
                self.finalistas = config.get('finalistas', ['Cosmo', 'Pip'])
        except Exception as e:
            print(f"⚠️ Aviso: config.json não encontrado: {e}")
            self.finalistas = ['Cosmo', 'Pip']

    async def votar(self, finalista):
        async with self.semaphore:
            try:
                # POST direto no formulário
                data = {
                    'finalist': finalista.lower(),
                    'amount': 'small'
                }

                async with self.session.post(
                    'https://hippo.metrorichmondzoo.com',
                    data=data,
                    timeout=5
                ) as resp:
                    if resp.status == 200:
                        async with self.lock:
                            self.stats['sucesso'] += 1
                            self.stats_por_finalista[finalista] += 1
                            self.voto_count += 1
                            voto_num = self.voto_count

                        if voto_num % 50 == 0:
                            print(f"✅ {voto_num:,} | C:{self.stats_por_finalista['Cosmo']} P:{self.stats_por_finalista['Pip']}")
                        return True
                    else:
                        async with self.lock:
                            self.stats['erro'] += 1
                        return False

            except Exception as e:
                async with self.lock:
                    self.stats['timeout'] += 1
                return False

    async def run(self, finalistas=None, votos_cada=5000):
        if finalistas is None:
            finalistas = self.finalistas

        total = len(finalistas) * votos_cada

        print(f"""
╔════════════════════════════════════════════════════════════════════╗
║              HIPPO VOTE - HYPERSPEED (HTTP DIRETO)                 ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  Finalistas: {finalistas}
  Votos por finalista: {votos_cada:,}
  Total: {total:,} votos
  Workers: {self.workers}
  Duração: ~1-2 minutos (HTTP puro, sem browser)
  Velocidade: ~{total/1.5:.0f} votos/minuto

⚡⚡⚡ HYPERSPEED ATIVADO! ⚡⚡⚡
""")

        # Criar session aiohttp
        connector = TCPConnector(limit_per_host=100)
        self.session = ClientSession(connector=connector)

        self.stats = defaultdict(int)
        inicio = datetime.now()
        tarefas = []

        for finalista in finalistas:
            for _ in range(votos_cada):
                tarefas.append(self.votar(finalista))

        random.shuffle(tarefas)

        print("⏳ Enviando votos...\n")

        # Executar tudo em paralelo
        await asyncio.gather(*tarefas)

        duracao = (datetime.now() - inicio).total_seconds()

        # Fechar session
        await self.session.close()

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
    votador = Votador(workers=64)
    await votador.run(['Cosmo', 'Pip'], votos_cada=5000)

if __name__ == "__main__":
    asyncio.run(main())
