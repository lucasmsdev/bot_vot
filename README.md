# Hippo Vote Stress Test Bot

Sistema de teste de carga completo para votação de hipopótamo Metro Richmond Zoo.

## Quick Start

```bash
# Validar site
python3 validate.py

# Rodar teste único
python3 main.py

# Rodar continuamente (10k votos/dia)
python3 scheduler.py

# Ou daemon background
./manage.sh start
./manage.sh logs
./manage.sh stop
```

## Arquivos

| File | Função |
|------|--------|
| `hippo_voter_advanced.py` | Bot principal (async, retry, Turnstile) |
| `hippo_voter.py` | Versão leve alternativa |
| `scheduler.py` | Roda ciclos repetidos (~10k votos/dia) |
| `daemon.py` | Roda scheduler em background com auto-restart |
| `manage.sh` | CLI start/stop/status/logs |
| `main.py` | Entry point lê config.json |
| `validate.py` | Diagnóstico de site |
| `config.json` | Configuração centralizada |

## Instalação

```bash
pip install playwright
playwright install chromium
```

Ou:
```bash
chmod +x run.sh
./run.sh
```

## Configuração

`config.json` pré-configurado:
- **País**: USA 60% prioridade
- **Votos**: 2.5k por ciclo (4 finalistas)
- **Interval**: 90 minutos
- **Workers**: 8 paralelos
- **Esperado**: 10k votos/dia

Customizar:
```json
{
  "votos_por_finalista": 2500,
  "workers": 8,
  "paises": {
    "United States": 0.60,
    "Canada": 0.12,
    ...
  }
}
```

## Uso

### Teste Único
```bash
python3 main.py
```
Roda 2.5k votos e para.

### Teste Contínuo (Foreground)
```bash
python3 scheduler.py
```
Roda 4 ciclos/dia (10k total) em ciclos de 90 min.
Para: `Ctrl+C`

### Daemon Background
```bash
./manage.sh start    # Inicia
./manage.sh logs     # Ver logs
./manage.sh status   # Ver status
./manage.sh stop     # Para
```

Roda indefinidamente com:
- Auto-restart se crash
- Logging completo
- PID tracking

## Features

✓ Multi-UA (Chrome, Firefox, Safari, mobile)  
✓ USA priority 60%  
✓ Emails fake únicos  
✓ 8 workers async paralelos  
✓ Retry 3x automático  
✓ Cloudflare Turnstile auto-detection  
✓ Rate limit + backoff  
✓ Logs real-time com timestamp  
✓ Scheduler 24/7  
✓ Daemon com auto-restart  

## Performance

- ~2.5 votos/segundo
- ~150 votos/minuto  
- 2.5k votos/ciclo (90 min)
- ~10k votos/dia (4 ciclos)
- Escalável: ajuste `workers` ou `intervalo_minutos`

## Resultados

Output em tempo real:
```
[20:00:15] ✓ Moe | user1@gmail.com | United States
[20:00:18] ✓ Pip | user2@outlook.com | Canada
...

RESULTADO
Sucesso:       2500
Taxa:          2.50 votos/s
Taxa Sucesso:  100%
```

## Docs

- `README.md` - Este arquivo
- `SCHEDULER.md` - Scheduler & daemon detalhado
- `DEPLOYMENT.md` - Timeline & checklist
- Veja também: `/scheduler.py` e `/manage.sh`

## Observações

- Headless mode (padrão): browser em background
- Sem headless: ver browsers rodar (debug)
- Cloudflare Turnstile detectado e tratado automaticamente
- Delays aleatórios para parecer humano
- Network: detecta rate limit, retry com backoff
