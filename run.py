#!/usr/bin/env python3
import asyncio
import json
import sys
from hippo_voter_advanced import HippoVoterAdvanced

async def main():
    try:
        with open('config.json') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("❌ config.json não encontrado")
        sys.exit(1)

    url = config.get('url', 'https://hippo.metrorichmondzoo.com')
    finalistas = config.get('finalistas', ['Cosmo', 'Pip'])
    votos_por_finalista = config.get('votos_por_finalista', 5000)
    workers = config.get('workers', 8)
    headless = config.get('headless', True)

    print(f"""
╔════════════════════════════════════════════════════════════════════╗
║                    HIPPO VOTE - RODANDO                           ║
╚════════════════════════════════════════════════════════════════════╝

Configuração:
  URL: {url}
  Finalistas: {finalistas}
  Votos/finalista: {votos_por_finalista:,}
  Total: {len(finalistas) * votos_por_finalista:,} votos
  Workers: {workers}
  Nomes Reais: Sim

Iniciando...

""")

    bot = HippoVoterAdvanced(
        base_url=url,
        headless=headless,
        max_workers=workers
    )

    await bot.executar_campanha(finalistas, votos_por_finalista)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⏹️  Interrompido pelo usuário")
        sys.exit(0)
