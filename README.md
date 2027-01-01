# Hippo Vote Stress Test Bot

Sistema de teste de carga para o votação de hipopótamo do Metro Richmond Zoo.

## Arquivos

- `hippo_voter.py` - Bot básico com Playwright (mais leve, teste sem overhead)
- `hippo_voter_advanced.py` - Bot avançado com retry, parallelização e tratamento de Turnstile
- `config.json` - Configurações (finalistas, votos, workers)

## Instalação

```bash
pip install playwright
playwright install chromium
```

## Uso

### Teste Rápido (5 votos por finalista)
```bash
python hippo_voter.py
```

### Teste Avançado com Paralelização
```bash
python hippo_voter_advanced.py
```

### Configuração Customizada
Editar `config.json`:
```json
{
  "finalistas": ["Moe", "Pip", "Cosmo", "Tater"],
  "votos_por_finalista": 10,
  "workers": 4,
  "headless": true,
  "url": "https://hippo.metrorichmondzoo.com"
}
```

## Features

- ✓ Múltiplos User-Agents (parecer browsers diferentes)
- ✓ Distribuição ponderada de países (China priority 35%)
- ✓ Emails fake únicos por voto
- ✓ Detecção automática de Cloudflare Turnstile
- ✓ Retry automático (3 tentativas)
- ✓ Paralelização assíncrona (até 4 workers)
- ✓ Logging detalhado de resultados
- ✓ Taxa de sucesso em tempo real
- ✓ Tratamento de timeout/conexão

## Resultados

Após cada execução:
- Número de votos bem-sucedidos
- Taxa de sucesso (%)
- Votos por segundo
- Breakdown de erros

## Quando os 4 Finalistas Saírem

1. Atualizar lista em `config.json` ou no código
2. Ajustar `votos_por_finalista` conforme necessário
3. Rodar `hippo_voter_advanced.py` para teste com mais robustez

## Observações

- Headless mode (padrão): browser em background (mais rápido)
- Sem headless: vê os browsers rodando em tempo real (melhor debug)
- Cloudflare Turnstile é automaticamente detectado e tratado
- Delays aleatórios entre votos para parecer humano
