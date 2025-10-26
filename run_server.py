#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para executar o servidor web DataJud
"""
import os
import sys

# Configurar encoding
os.environ['PYTHONIOENCODING'] = 'utf-8'

print("Iniciando DataJud API Client...")

try:
    # Importar aplicação
    from web_app import app
    
    print("✓ Aplicação carregada com sucesso")
    print("✓ Servidor iniciando em http://localhost:5000")
    print("✓ Pressione Ctrl+C para parar")
    
    # Executar servidor
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5000,
        use_reloader=False
    )
    
except Exception as e:
    print(f"Erro: {e}")
    sys.exit(1)

