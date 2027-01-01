#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="$SCRIPT_DIR/hippo_daemon.log"
PID_FILE="$SCRIPT_DIR/hippo.pid"

start() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if kill -0 "$PID" 2>/dev/null; then
            echo "❌ Daemon já está rodando (PID: $PID)"
            return 1
        else
            rm "$PID_FILE"
        fi
    fi

    echo "🚀 Iniciando daemon..."
    nohup python3 "$SCRIPT_DIR/daemon.py" "$LOG_FILE" > /dev/null 2>&1 &
    DAEMON_PID=$!
    echo $DAEMON_PID > "$PID_FILE"

    sleep 2
    if ps -p $DAEMON_PID > /dev/null; then
        echo "✅ Daemon iniciado (PID: $DAEMON_PID)"
        echo "📋 Logs: tail -f $LOG_FILE"
        return 0
    else
        echo "❌ Falha ao iniciar daemon"
        rm -f "$PID_FILE"
        return 1
    fi
}

stop() {
    if [ ! -f "$PID_FILE" ]; then
        echo "❌ Daemon não está rodando"
        return 1
    fi

    PID=$(cat "$PID_FILE")
    if ! ps -p "$PID" > /dev/null 2>&1; then
        echo "❌ Daemon não está rodando (PID $PID não encontrado)"
        rm -f "$PID_FILE"
        return 1
    fi

    echo "⏹️  Encerrando daemon (PID: $PID)..."
    kill "$PID"

    for i in {1..10}; do
        if ! ps -p "$PID" > /dev/null 2>&1; then
            rm -f "$PID_FILE"
            echo "✅ Daemon encerrado"
            return 0
        fi
        sleep 1
    done

    echo "⚠️  Forçando encerramento..."
    kill -9 "$PID"
    rm -f "$PID_FILE"
    echo "✅ Daemon encerrado (forçado)"
    return 0
}

status() {
    if [ ! -f "$PID_FILE" ]; then
        echo "⭕ Daemon não está rodando"
        return 1
    fi

    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "✅ Daemon rodando (PID: $PID)"

        if [ -f "$LOG_FILE" ]; then
            echo ""
            echo "📊 Últimas linhas do log:"
            tail -5 "$LOG_FILE"
        fi
        return 0
    else
        echo "⭕ Daemon não está rodando (PID $PID não encontrado)"
        rm -f "$PID_FILE"
        return 1
    fi
}

logs() {
    if [ ! -f "$LOG_FILE" ]; then
        echo "❌ Arquivo de log não encontrado"
        return 1
    fi

    echo "📋 Acompanhando logs (Ctrl+C para sair)..."
    tail -f "$LOG_FILE"
}

case "$1" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        stop
        sleep 2
        start
        ;;
    status)
        status
        ;;
    logs)
        logs
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status|logs}"
        echo ""
        echo "Exemplos:"
        echo "  $0 start          - Inicia daemon em background"
        echo "  $0 stop           - Para daemon"
        echo "  $0 restart        - Reinicia daemon"
        echo "  $0 status         - Mostra status"
        echo "  $0 logs           - Acompanha logs em tempo real"
        exit 1
        ;;
esac
