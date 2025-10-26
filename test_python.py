print("Python está funcionando!")
print("Testando importações...")

try:
    import flask
    print("✓ Flask importado com sucesso")
except ImportError as e:
    print(f"✗ Erro ao importar Flask: {e}")

try:
    import requests
    print("✓ Requests importado com sucesso")
except ImportError as e:
    print(f"✗ Erro ao importar Requests: {e}")

try:
    from web_app import app
    print("✓ Web app importado com sucesso")
except ImportError as e:
    print(f"✗ Erro ao importar web_app: {e}")

print("Teste concluído!")

