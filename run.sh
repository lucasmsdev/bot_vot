#!/bin/bash

echo "================================"
echo "Hippo Vote Stress Test Bot"
echo "================================"

if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado. Instale Python 3.8+"
    exit 1
fi

echo "📦 Instalando dependências..."
pip install -q playwright

echo "📱 Instalando navegador Chromium..."
playwright install chromium

echo ""
echo "🚀 Iniciando teste..."
echo ""

python3 main.py

echo ""
echo "✅ Teste concluído!"
