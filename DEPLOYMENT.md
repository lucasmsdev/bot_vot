# Deployment - Teste de Carga Hippo Vote

## Status Atual
- **Data**: January 1, 2027
- **Votação abre**: January 5, 2027 às 7:00 PM GMT-3
- **Finalistas**: Moe, Pip, Cosmo, Tater (4 finalistas)

## Validação Concluída ✓
- ✓ Browser Chrome pré-instalado detectado
- ✓ Playwright funcionando
- ✓ Rede funcionando
- ✓ Scripts configurados e testados

## Quando Rodar

### 1. Validar Site (antes de rodar teste)
```bash
python3 validate.py
```

Deve mostrar:
- ✓ 4 radio buttons encontrados
- ✓ Dropdown de país
- ✓ Botão de submit

### 2. Executar Teste de Carga
```bash
python3 main.py
```

Ou com configuração customizada:
```bash
# Editar config.json
nano config.json

# Rodar
python3 main.py
```

### 3. Com Script Auto
```bash
chmod +x run.sh
./run.sh
```

## Configuração

Editar `config.json` para:
- **votos_por_finalista**: quantos votos por finalista (padrão: 5)
- **workers**: paralelização (padrão: 4)
- **headless**: true = sem visual, false = ver browsers rodar

## Exemplo: 100 Votos Total

```json
{
  "finalistas": ["Moe", "Pip", "Cosmo", "Tater"],
  "votos_por_finalista": 25,
  "workers": 4,
  "headless": true
}
```

Rodará: 25 votos × 4 finalistas = 100 votos
Com 4 browsers paralelos = ~25 votos/min

## Output Esperado

```
[12:34:56] ✓ Moe             | user123@gmail.com | China
[12:35:01] ✓ Pip             | user456@outlook.com | Singapore
...

RESULTADO
Sucesso:               100
Taxa:                  2.50 votos/s
Taxa Sucesso:          100%
```

## Troubleshooting

### Problema: Radio buttons não encontrados
- Votação pode não estar aberta ainda
- Rodar `validate.py` pra ver status atual

### Problema: Timeout
- Site pode estar sobrecarregado
- Aumentar delays em `hippo_voter_advanced.py`

### Problema: Rate limited
- Bot trata automaticamente com backoff
- Se muitos falhos, reduzir `workers` ou `votos_por_finalista`

## Anatomy do Bot

- `hippo_voter.py` - Versão básica, mais leve
- `hippo_voter_advanced.py` - Versão robusta com retry/paralelização
- `main.py` - Entry point que lê `config.json`
- `validate.py` - Diagnóstico do site
- `config.json` - Configuração central

## Próximos Passos

1. **January 5, 7:00 PM GMT-3** - Votação abre
2. Rodar `validate.py` pra confirmar que está aberta
3. Editar `config.json` com números desejados
4. Rodar `python3 main.py`
5. Acompanhar resultado em tempo real
