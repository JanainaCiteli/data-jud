#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para iniciar o DataJud API Client
"""
import os
import sys
import time

# Configurar encoding
os.environ['PYTHONIOENCODING'] = 'utf-8'

def main():
    """Função principal"""
    print("=" * 60)
    print("DataJud API Client - Iniciando Servidor")
    print("=" * 60)
    
    try:
        # Importar aplicação
        from web_app import app
        
        print("✓ Aplicação importada com sucesso")
        print("✓ Iniciando servidor web...")
        print("✓ URL: http://localhost:5000")
        print("✓ Pressione Ctrl+C para parar")
        print("=" * 60)
        
        # Executar servidor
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
        sys.exit(1)
        
    except Exception as e:
        print(f"✗ Erro ao iniciar servidor: {e}")
        print("   Verifique os logs para mais detalhes")
        sys.exit(1)

if __name__ == '__main__':
    main()

