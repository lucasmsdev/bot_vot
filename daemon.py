#!/usr/bin/env python3
import subprocess
import sys
import os
from datetime import datetime
import signal
import time

class HippoDaemon:
    def __init__(self, log_file='hippo_daemon.log'):
        self.log_file = log_file
        self.process = None
        self.running = True
        signal.signal(signal.SIGINT, self._handle_interrupt)
        signal.signal(signal.SIGTERM, self._handle_interrupt)

    def _log(self, msg):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_msg = f"[{timestamp}] {msg}"
        print(log_msg)
        with open(self.log_file, 'a') as f:
            f.write(log_msg + '\n')

    def _handle_interrupt(self, sig, frame):
        self._log("Encerrando daemon...")
        self.running = False
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.process.kill()
        sys.exit(0)

    def iniciar(self):
        self._log("="*80)
        self._log("HIPPO VOTE DAEMON INICIADO")
        self._log("="*80)

        while self.running:
            try:
                self._log("Iniciando scheduler...")

                self.process = subprocess.Popen(
                    [sys.executable, 'scheduler.py'],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                for linha in iter(self.process.stdout.readline, ''):
                    if linha:
                        self._log(linha.rstrip())

                self.process.wait()

                if not self.running:
                    break

                self._log("Scheduler encerrou. Reiniciando em 30 segundos...")
                time.sleep(30)

            except Exception as e:
                self._log(f"❌ Erro: {e}")
                self._log("Tentando novamente em 30 segundos...")
                time.sleep(30)

        self._log("Daemon encerrado.")

def main():
    print("""
╔════════════════════════════════════════╗
║  HIPPO VOTE DAEMON                     ║
║  Roda scheduler em background          ║
╚════════════════════════════════════════╝
""")

    if len(sys.argv) > 1:
        log_file = sys.argv[1]
    else:
        log_file = 'hippo_daemon.log'

    daemon = HippoDaemon(log_file)
    daemon.iniciar()

if __name__ == "__main__":
    main()
