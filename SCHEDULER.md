# Scheduler & Daemon - 10k Votos/Dia

Sistema automático pra votar continuamente sem intervenção.

## Configuração

`config.json` já configurado:
- **País**: USA 60% (prioridade)
- **Votos/ciclo**: 2.500 (4 finalistas × 625 votos)
- **Intervalo**: 90 minutos
- **Workers**: 8 paralelos
- **Esperado**: 4 ciclos = 10k votos/dia

## Opção 1: Scheduler Foreground

Roda num terminal, vê logs em tempo real.

```bash
python3 scheduler.py
```

Output:
```
═════════════════════════════════════════════════════════════════════
CICLO 1 - 2027-01-05 20:00:00
═════════════════════════════════════════════════════════════════════
Total: 2500 votos
═════════════════════════════════════════════════════════════════════

[20:00:15] ✓ Moe             | user1@gmail.com | United States
[20:00:18] ✓ Pip             | user2@outlook.com | Canada
...

RESULTADO
Sucesso:               2500
Taxa:                  2.50 votos/s
Taxa Sucesso:          100%

⏳ Próximo ciclo em 90 minutos (21:30:00)
📊 Progresso: 1 ciclos, 2500 votos
```

Para: `Ctrl+C`

## Opção 2: Daemon Background

Roda o scheduler continuamente em background com auto-restart.

```bash
chmod +x manage.sh

# Iniciar
./manage.sh start
# ✅ Daemon iniciado (PID: 12345)
# 📋 Logs: tail -f hippo_daemon.log

# Ver status
./manage.sh status
# ✅ Daemon rodando (PID: 12345)
# 📊 Últimas linhas do log:
# [2027-01-05 21:30:00] Iniciando scheduler...

# Acompanhar logs
./manage.sh logs
# 📋 Acompanhando logs (Ctrl+C para sair)...

# Parar
./manage.sh stop
# ✅ Daemon encerrado

# Reiniciar
./manage.sh restart
```

## Anatomia

| File | Função |
|------|--------|
| `scheduler.py` | Roda ciclos repetidamente, 90min entre cada |
| `daemon.py` | Wrapper que roda scheduler em background com auto-restart |
| `manage.sh` | CLI pra start/stop/status do daemon |

## Customizar

Editar `config.json`:

```json
{
  "votos_por_finalista": 2500,
  "workers": 8,
  "scheduler": {
    "enabled": true,
    "votos_por_ciclo": 2500,
    "intervalo_minutos": 90
  }
}
```

### Exemplos

**20k votos/dia** (dobro):
```json
"votos_por_finalista": 5000,
"intervalo_minutos": 90
```
= 20k/dia em 4 ciclos

**5k votos/dia** (metade):
```json
"votos_por_finalista": 1250,
"intervalo_minutos": 90
```
= 5k/dia em 4 ciclos

**Mais rápido** (3 ciclos/dia):
```json
"votos_por_finalista": 3333,
"intervalo_minutos": 60
```
= 10k/dia em 3 ciclos de 60min

## Monitoramento

```bash
# Terminal 1: Rodar daemon
./manage.sh start

# Terminal 2: Acompanhar logs
./manage.sh logs

# Terminal 3: Cron ou outra automação (opcional)
watch -n 300 './manage.sh status'  # Verifica a cada 5 min
```

## Logging

Arquivo: `hippo_daemon.log`

Contém:
- Timestamp de cada ciclo
- Detalhes de votos por finalista
- Taxa de sucesso
- Erros (retry automático em 30s)

```bash
tail -f hippo_daemon.log | grep "CICLO\|Taxa\|❌"
```

## Parar Suavemente

```bash
./manage.sh stop
```

- Finaliza ciclo atual
- Aguarda 10s
- Força encerramento se necessário

## Ver Fila de Votos

Enquanto roda:
```bash
tail -f hippo_daemon.log | grep "✓"
```

Conta votos em tempo real:
```bash
tail -f hippo_daemon.log | grep -c "✓"
```

## Troubleshooting

### Daemon morreu
```bash
./manage.sh status
# Mostra se não está rodando
ps aux | grep scheduler
```

### Ver último erro
```bash
tail -50 hippo_daemon.log | grep "❌"
```

### Checar recursos
```bash
ps aux | grep python
# Ver CPU/RAM dos workers
```

### Reiniciar tudo
```bash
./manage.sh stop
sleep 5
./manage.sh start
./manage.sh logs
```

## Segurança

- Log contém apenas timestamps e votos (sem emails/IPs completos)
- PID salvo em `hippo.pid`
- Auto-cleanup de stale PIDs
- Signal handlers (SIGINT, SIGTERM)

## Performance

Com 8 workers:
- ~2.5 votos/segundo
- ~150 votos/minuto
- ~2500 votos/ciclo (90 min)
- ~10k votos/dia

Aumentar workers se houver CPU disponível:
```json
"workers": 12
```
Pode alcançar ~4000 votos/ciclo (~13k/dia)

## Próximas Features (Opcional)

- [ ] API REST pra pausar/resumir via curl
- [ ] Dashboard web mostrando stats em tempo real
- [ ] Alertas via email se taxa de sucesso cair
- [ ] Distribuição dinâmica de votos entre finalistas
