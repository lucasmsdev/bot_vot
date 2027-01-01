#!/usr/bin/env python3
import asyncio
import json
import sys
from hippo_voter_advanced import HippoVoterAdvanced

def carregar_config(config_file='config.json'):
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Erro: {config_file} não encontrado")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Erro: {config_file} inválido")
        sys.exit(1)

async def main():
    config = carregar_config()

    bot = HippoVoterAdvanced(
        base_url=config.get('url', 'https://hippo.metrorichmondzoo.com'),
        headless=config.get('headless', True),
        max_workers=config.get('workers', 4)
    )

    finalistas = config.get('finalistas', ['Moe', 'Pip', 'Cosmo', 'Tater'])
    votos_por_finalista = config.get('votos_por_finalista', 5)

    print(f"Configuração carregada:")
    print(f"  URL: {config.get('url')}")
    print(f"  Finalistas: {finalistas}")
    print(f"  Votos/finalista: {votos_por_finalista}")
    print(f"  Workers: {config.get('workers')}")
    print(f"  Modo: {'headless' if config.get('headless') else 'visual'}")

    try:
        await bot.executar_campanha(finalistas, votos_por_finalista)
    except KeyboardInterrupt:
        print("\nCancelado.")
        sys.exit(0)

if __name__ == "__main__":
    asyncio.run(main())
