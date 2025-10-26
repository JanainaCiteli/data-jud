# -*- coding: utf-8 -*-
"""
Script para executar a aplicação web DataJud API Client
Configuração UTF-8 para Português Brasil
"""
import os
import sys
import locale

# Configurar encoding UTF-8
if sys.platform.startswith('win'):
    # Windows - configurar UTF-8
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    try:
        # Tentar configurar locale para UTF-8
        locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
    except:
        try:
            # Fallback para locale padrão
            locale.setlocale(locale.LC_ALL, '')
        except:
            pass

# Configurar variáveis de ambiente
os.environ['FLASK_APP'] = 'web_app.py'
os.environ['FLASK_ENV'] = 'development'

# Importar e executar aplicação
if __name__ == '__main__':
    from web_app import app
    
    print("=" * 60)
    print("DataJud API Client - Aplicação Web")
    print("=" * 60)
    print("Iniciando servidor web...")
    print("URL: http://localhost:5000")
    print("Pressione Ctrl+C para parar o servidor")
    print("=" * 60)
    
    try:
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000,
            use_reloader=True,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\nServidor interrompido pelo usuário")
    except Exception as e:
        print(f"Erro ao iniciar servidor: {e}")
        sys.exit(1)








