#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para lançar o servidor web DataJud
"""
import os
import sys
import time
import subprocess
import threading

def check_port(port=5000):
    """Verifica se a porta está em uso"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    return result == 0

def start_server():
    """Inicia o servidor web"""
    print("=" * 60)
    print("DataJud API Client - Servidor Web")
    print("=" * 60)
    
    # Verificar se a porta está em uso
    if check_port(5000):
        print("⚠️  Porta 5000 já está em uso")
        print("   Verifique se o servidor já está rodando")
        print("   Acesse: http://localhost:5000")
        return
    
    try:
        print("✓ Iniciando servidor web...")
        print("✓ URL: http://localhost:5000")
        print("✓ Pressione Ctrl+C para parar")
        print("=" * 60)
        
        # Importar e executar
        from web_app import app
        
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000,
            use_reloader=False,
            threaded=True
        )
        
    except ImportError as e:
        print(f"✗ Erro de importação: {e}")
        print("   Verifique se todas as dependências estão instaladas")
        print("   Execute: pip install -r requirements.txt")
        
    except Exception as e:
        print(f"✗ Erro ao iniciar servidor: {e}")
        print("   Verifique os logs para mais detalhes")

if __name__ == '__main__':
    start_server()

