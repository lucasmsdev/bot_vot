#!/usr/bin/env python3
import asyncio
import json
import sys
from datetime import datetime, timedelta
from hippo_voter_advanced import HippoVoterAdvanced
import signal

class HippoScheduler:
    def __init__(self, config_file='config.json'):
        with open(config_file) as f:
            self.config = json.load(f)

        self.running = True
        self.ciclo = 0
        signal.signal(signal.SIGINT, self._handle_interrupt)

    def _handle_interrupt(self, sig, frame):
        print("\n\n⏹️  Encerrando scheduler...")
        self.running = False

    async def rodar_ciclo(self):
        self.ciclo += 1

        bot = HippoVoterAdvanced(
            base_url=self.config['url'],
            headless=self.config['headless'],
            max_workers=self.config['workers']
        )

        finalistas = self.config['finalistas']
        votos_por_finalista = self.config['votos_por_finalista']

        print(f"\n{'='*120}")
        print(f"CICLO {self.ciclo} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*120}")
        print(f"Total: {len(finalistas) * votos_por_finalista} votos")
        print(f"{'='*120}\n")

        await bot.executar_campanha(finalistas, votos_por_finalista)

        return bot.stats

    async def executar_scheduler(self):
        scheduler_config = self.config.get('scheduler', {})

        if not scheduler_config.get('enabled'):
            print("⚠️  Scheduler desativado em config.json")
            return

        intervalo = scheduler_config.get('intervalo_minutos', 90)

        print(f"\n{'='*120}")
        print(f"SCHEDULER INICIADO - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*120}")
        print(f"Votos/ciclo: {self.config['votos_por_finalista'] * len(self.config['finalistas'])}")
        print(f"Intervalo: {intervalo} minutos")
        print(f"Esperado: ~10k votos/dia (4 ciclos)")
        print(f"{'='*120}\n")

        stats_globais = {
            'ciclos_completados': 0,
            'total_sucesso': 0,
            'total_erros': 0,
            'tempo_inicio': datetime.now()
        }

        while self.running:
            try:
                stats = await self.rodar_ciclo()

                stats_globais['ciclos_completados'] += 1
                stats_globais['total_sucesso'] += stats.get('sucesso', 0)
                stats_globais['total_erros'] += stats.get('erro', 0)

                if self.running:
                    tempo_espera = intervalo * 60
                    prox_ciclo = datetime.now() + timedelta(seconds=tempo_espera)

                    print(f"\n⏳ Próximo ciclo em {intervalo} minutos ({prox_ciclo.strftime('%H:%M:%S')})")
                    print(f"📊 Progresso: {stats_globais['ciclos_completados']} ciclos, {stats_globais['total_sucesso']} votos")

                    await asyncio.sleep(tempo_espera)

            except Exception as e:
                print(f"\n❌ Erro no ciclo: {e}")
                print(f"Tentando novamente em 5 minutos...")
                await asyncio.sleep(300)

        duracao = datetime.now() - stats_globais['tempo_inicio']
        horas = duracao.total_seconds() / 3600

        print(f"\n\n{'='*120}")
        print(f"SCHEDULER ENCERRADO")
        print(f"{'='*120}")
        print(f"Ciclos completados: {stats_globais['ciclos_completados']}")
        print(f"Total de votos:     {stats_globais['total_sucesso']}")
        print(f"Total de erros:     {stats_globais['total_erros']}")
        print(f"Duração:            {horas:.1f} horas")
        if horas > 0:
            print(f"Taxa:               {stats_globais['total_sucesso'] / horas:.0f} votos/hora")
        print(f"{'='*120}\n")

async def main():
    scheduler = HippoScheduler()
    await scheduler.executar_scheduler()

if __name__ == "__main__":
    asyncio.run(main())
