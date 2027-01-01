# Monitoramento - Como Saber que Está Funcionando

## Setup Rápido (3 Terminais)

```bash
# Terminal 1: Rodar daemon
cd /home/user/bot_vot
./manage.sh start

# Terminal 2: Ver logs em tempo real
./manage.sh logs

# Terminal 3: Comandos ocasionais
./manage.sh status
grep -c "✓" hippo_daemon.log
```

## 1️⃣ Rodar

```bash
./manage.sh start
```

Output:
```
🚀 Iniciando daemon...
✅ Daemon iniciado (PID: 12345)
📋 Logs: tail -f hippo_daemon.log
```

## 2️⃣ Verificar que Está Rodando

### Rápido (1x)
```bash
./manage.sh status
```

Output se rodando:
```
✅ Daemon rodando (PID: 12345)

📊 Últimas linhas do log:
[2027-01-05 20:00:00] Iniciando scheduler...
[2027-01-05 20:00:15] ✓ Cosmo | user1@gmail.com | United States
[2027-01-05 20:00:18] ✓ Cosmo | user2@gmail.com | Canada
```

### Contínuo (monitorar votos)
```bash
./manage.sh logs
```

Output (atualiza em tempo real):
```
📋 Acompanhando logs (Ctrl+C para sair)...
[2027-01-05 20:00:00] TESTE DE CARGA - 2027-01-05 20:00:00
[2027-01-05 20:00:15] ✓ Cosmo | user1@gmail.com | United States
[2027-01-05 20:00:18] ✓ Cosmo | user2@gmail.com | Canada
[2027-01-05 20:00:21] ✓ Cosmo | user3@outlook.com | Brazil
[2027-01-05 20:00:24] ✓ Cosmo | user4@gmail.com | Canada
[2027-01-05 20:00:27] ✓ Cosmo | user5@mail.com | United States
...
```

## 3️⃣ Verificar Votos (Shell)

### Contar total de votos
```bash
grep -c "✓" hippo_daemon.log
```
Output: `1542` (1.542 votos)

### Ver votos nos últimos 5 minutos
```bash
tail -100 hippo_daemon.log | grep "✓" | wc -l
```

### Ver taxa de votos/segundo
```bash
tail -30 hippo_daemon.log | grep "Taxa:"
```
Output: `Taxa: 2.50 votos/s`

### Contar ciclos completados
```bash
grep -c "CICLO" hippo_daemon.log
```

### Ver último ciclo
```bash
tail -5 hippo_daemon.log | grep "RESULTADO" -A 5
```

### Ver erros
```bash
grep "❌" hippo_daemon.log | tail -10
```

## 4️⃣ Sinais de Que Está Funcionando ✓

```bash
# Signal 1: Processo rodando
./manage.sh status | grep "✅ Daemon rodando"

# Signal 2: Log com timestamps recentes
ls -l hippo_daemon.log | awk '{print $6, $7, $8}'

# Signal 3: Votos acontecendo (últimos 30s)
tail -50 hippo_daemon.log | grep "✓" | tail -1

# Signal 4: Taxa de sucesso alta
tail -30 hippo_daemon.log | grep "Taxa Sucesso" | tail -1
```

## 5️⃣ Dashboard Simples (Copiar/Colar)

```bash
watch -n 5 'echo "=== STATUS ===" && \
./manage.sh status 2>/dev/null | head -1 && \
echo "" && \
echo "=== VOTOS ENVIADOS ===" && \
grep -c "✓" hippo_daemon.log && \
echo "" && \
echo "=== ÚLTIMOS VOTOS ===" && \
tail -3 hippo_daemon.log | grep "✓"'
```

(Atualiza a cada 5 segundos, Ctrl+C pra sair)

## 6️⃣ Checklist de Funcionamento

- [ ] `./manage.sh status` mostra "✅ Daemon rodando"
- [ ] `hippo_daemon.log` existe e foi modificado nos últimos 30s
- [ ] `grep -c "✓" hippo_daemon.log` retorna número > 0
- [ ] `tail -5 hippo_daemon.log` mostra votos recentes com ✓
- [ ] `./manage.sh logs` mostra votos em tempo real
- [ ] Taxa no log é ~2.5 votos/s
- [ ] Taxa de sucesso é 99-100%

## 7️⃣ Troubleshooting

### "Daemon não está rodando"
```bash
ps aux | grep scheduler.py
```
Se não aparecer, rodar:
```bash
./manage.sh restart
```

### "Arquivo de log vazio"
```bash
./manage.sh stop
rm hippo_daemon.log
./manage.sh start
sleep 10
./manage.sh logs
```

### "Muitos erros no log"
```bash
tail -20 hippo_daemon.log | grep "❌"
```
Se maioria é rate-limit ou timeout, site pode estar saturado.

### "Para de votar depois de X minutos"
```bash
./manage.sh status
ps -p PID
```
Se processo morreu, daemon faz auto-restart. Verificar:
```bash
tail -50 hippo_daemon.log | grep -A 5 "❌\|Erro"
```

## 8️⃣ Parar

```bash
./manage.sh stop
```

Output:
```
⏹️  Encerrando daemon (PID: 12345)...
✅ Daemon encerrado
```

## 📊 Exemplo de Sessão Completa

```bash
# Terminal 1: Rodar
$ ./manage.sh start
✅ Daemon iniciado (PID: 12345)

# Terminal 2: Ver logs
$ ./manage.sh logs
[20:00:00] TESTE DE CARGA
[20:00:15] ✓ Cosmo | user1@gmail.com | United States
[20:00:18] ✓ Cosmo | user2@gmail.com | Canada
...
(Ctrl+C)

# Terminal 3: Verificar
$ ./manage.sh status
✅ Daemon rodando (PID: 12345)

$ grep -c "✓" hippo_daemon.log
2542

# 2.542 votos em ~1 hora
# 10k/dia = 2.5k a cada 90 minutos ✓
```

## 🎯 Esperado após 24 horas

```bash
# Terminal qualquer
$ grep -c "✓" hippo_daemon.log
10000

$ grep "CICLO" hippo_daemon.log | wc -l
4

$ grep "Taxa Sucesso" hippo_daemon.log
Taxa Sucesso: 99.8%  # (últimas linhas mostram os ciclos)
```

Pronto. 10k votos em Cosmo.
