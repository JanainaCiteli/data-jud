#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script simples para iniciar o servidor web
"""
import os
import sys

# Configurar encoding
os.environ['PYTHONIOENCODING'] = 'utf-8'

print("=" * 60)
print("DataJud API Client - Iniciando Servidor Web")
print("=" * 60)

try:
    # Importar e executar
    from web_app import app
    
    print("✓ Aplicação importada com sucesso")
    print("✓ Iniciando servidor em http://localhost:5000")
    print("✓ Pressione Ctrl+C para parar")
    print("=" * 60)
    
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5000,
        use_reloader=False,
        threaded=True
    )
    
except ImportError as e:
    print(f"✗ Erro de importação: {e}")
    print("Verifique se todas as dependências estão instaladas")
    sys.exit(1)
    
except Exception as e:
    print(f"✗ Erro ao iniciar servidor: {e}")
    sys.exit(1)

