# -*- coding: utf-8 -*-
"""
Teste de Busca com Extração de Participantes no Portal
Demonstra como usar a API de busca com extração de participantes
"""
import requests
import json
from datetime import datetime

# URL base da API (assumindo que o servidor está rodando localmente)
BASE_URL = "http://localhost:5000"

def test_search_with_participants():
    """Testa busca com extração de participantes"""
    
    print("="*80)
    print("TESTE DE BUSCA COM EXTRAÇÃO DE PARTICIPANTES")
    print("="*80)
    
    # Configuração da pesquisa
    search_data = {
        "type": "keywords",
        "query": "precatório",
        "trf": "trf1",
        "size": 5,  # Limita a 5 resultados para teste
        "page": 1,
        "extract_participants": True
    }
    
    print("\nConfiguração da Pesquisa:")
    print(f"  Tipo: {search_data['type']}")
    print(f"  Query: {search_data['query']}")
    print(f"  TRF: {search_data['trf']}")
    print(f"  Tamanho: {search_data['size']}")
    print(f"  Extrair Participantes: {search_data['extract_participants']}")
    
    try:
        # Faz a requisição
        print("\nEnviando requisição para /api/search-participants...")
        response = requests.post(
            f"{BASE_URL}/api/search-participants",
            json=search_data,
            headers={'Content-Type': 'application/json'}
        )
        
        # Verifica resposta
        if response.status_code == 200:
            result = response.json()
            
            print("\n" + "="*80)
            print("RESULTADOS DA PESQUISA")
            print("="*80)
            
            # Informações gerais
            print(f"\nTotal de Processos Encontrados: {result.get('total', 0)}")
            print(f"Página Atual: {result.get('current_page', 1)}")
            print(f"Total de Páginas: {result.get('total_pages', 1)}")
            
            # Resumo de participantes
            participants_summary = result.get('participants_summary', {})
            if participants_summary:
                print(f"\nTotal de Participantes Encontrados: {participants_summary.get('total', 0)}")
                
                # Participantes por tipo
                by_type = participants_summary.get('by_type', {})
                if by_type:
                    print("\nParticipantes por Tipo:")
                    for tipo, count in by_type.items():
                        print(f"  {tipo}: {count}")
                
                # Nomes únicos encontrados
                unique_names = participants_summary.get('unique_names', [])
                if unique_names:
                    print(f"\nNomes Únicos Encontrados ({len(unique_names)}):")
                    for i, nome in enumerate(unique_names[:10], 1):  # Primeiros 10
                        print(f"  {i}. {nome}")
                    if len(unique_names) > 10:
                        print(f"  ... e mais {len(unique_names) - 10}")
            
            # Detalhes dos processos
            processes = result.get('processes', result.get('hits', []))
            if processes:
                print(f"\n{'='*80}")
                print("DETALHES DOS PROCESSOS")
                print("="*80)
                
                for i, process in enumerate(processes, 1):
                    print(f"\nProcesso {i}:")
                    print(f"  Número: {process.get('numero_processo', 'N/A')}")
                    print(f"  Assunto: {process.get('assunto', 'N/A')}")
                    print(f"  Classe: {process.get('classe_judicial', 'N/A')}")
                    print(f"  TRF: {process.get('trf', 'N/A')}")
                    
                    # Participantes deste processo
                    participants_count = process.get('participants_count', 0)
                    if participants_count > 0:
                        print(f"  Participantes: {participants_count}")
                        
                        participants = process.get('participants', [])
                        for j, p in enumerate(participants[:3], 1):  # Primeiros 3
                            dados = p.get('dados', {})
                            nome = dados.get('nome', 'N/A')
                            cpf = dados.get('cpf', 'N/A')
                            print(f"    {j}. {nome} - {cpf}")
                        
                        if participants_count > 3:
                            print(f"    ... e mais {participants_count - 3}")
            
            # Salva resultado completo em arquivo
            filename = f"search_with_participants_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            print(f"\n{'='*80}")
            print(f"Resultado completo salvo em: {filename}")
            print("="*80)
            
        else:
            print(f"\nErro na requisição: {response.status_code}")
            print(f"Resposta: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("\nERRO: Não foi possível conectar ao servidor.")
        print("Certifique-se de que o servidor está rodando em", BASE_URL)
        print("\nPara iniciar o servidor, execute:")
        print("  python web_app.py")
    
    except Exception as e:
        print(f"\nErro no teste: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")

def test_api_status():
    """Testa se a API está online"""
    try:
        response = requests.get(f"{BASE_URL}/api/status")
        if response.status_code == 200:
            print("✓ API está online")
            return True
        else:
            print(f"✗ API retornou status {response.status_code}")
            return False
    except:
        print("✗ Não foi possível conectar à API")
        return False

def main():
    """Função principal"""
    print("Testando conectividade com a API...")
    
    if test_api_status():
        print("\nExecutando teste de busca com participantes...\n")
        test_search_with_participants()
    else:
        print("\nPor favor, inicie o servidor primeiro:")
        print("  python web_app.py")
    
    print("\n" + "="*80)
    print("Teste concluído")
    print("="*80)

if __name__ == '__main__':
    main()


