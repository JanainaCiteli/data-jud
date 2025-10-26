#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste da funcionalidade de busca por precatório com extração de participantes
"""

import requests
import json
import time
from datetime import datetime

def test_precatorio_search():
    """Testa a busca por precatório com extração de participantes"""
    
    print("="*80)
    print("TESTE: Busca por Precatório com Extração de Participantes")
    print("="*80)
    
    # URL do servidor
    base_url = "http://localhost:5000"
    
    # Testa se o servidor está rodando
    try:
        response = requests.get(f"{base_url}/api/status", timeout=5)
        if response.status_code == 200:
            print("✅ Servidor está rodando")
        else:
            print("❌ Servidor não está respondendo corretamente")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao conectar ao servidor: {e}")
        print("💡 Certifique-se de que o servidor está rodando: python web_app.py")
        return False
    
    # Dados da pesquisa
    search_data = {
        "type": "keywords",
        "query": "precatório",
        "size": 5,
        "extract_participants": True
    }
    
    print(f"\n🔍 Executando busca por: '{search_data['query']}'")
    print(f"📊 Tamanho da busca: {search_data['size']} resultados")
    print(f"👥 Extração de participantes: {search_data['extract_participants']}")
    
    # Executa a busca
    try:
        start_time = time.time()
        response = requests.post(
            f"{base_url}/api/search-participants",
            json=search_data,
            timeout=30
        )
        end_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Busca executada com sucesso em {end_time - start_time:.2f} segundos")
            
            # Analisa os resultados
            analyze_results(result)
            
            # Salva resultado em arquivo
            save_test_result(result)
            
            return True
        else:
            print(f"❌ Erro na busca: {response.status_code}")
            print(f"Resposta: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro na requisição: {e}")
        return False

def analyze_results(result):
    """Analisa os resultados da busca"""
    
    print("\n" + "="*60)
    print("ANÁLISE DOS RESULTADOS")
    print("="*60)
    
    # Informações gerais
    total_processes = result.get('total', 0)
    processes = result.get('processes', result.get('hits', []))
    participants_summary = result.get('participants_summary', {})
    
    print(f"📋 Total de processos encontrados: {total_processes}")
    print(f"📄 Processos retornados: {len(processes)}")
    
    # Resumo de participantes
    if participants_summary:
        print(f"\n👥 RESUMO DE PARTICIPANTES:")
        print(f"   Total de participantes: {participants_summary.get('total', 0)}")
        print(f"   Nomes únicos: {len(participants_summary.get('unique_names', []))}")
        
        # Participantes por tipo
        by_type = participants_summary.get('by_type', {})
        if by_type:
            print(f"   Por tipo:")
            for tipo, count in by_type.items():
                print(f"     - {tipo}: {count}")
    
    # Análise dos processos
    print(f"\n📊 ANÁLISE DOS PROCESSOS:")
    
    processes_with_participants = 0
    total_participants = 0
    
    for i, process in enumerate(processes[:3], 1):  # Primeiros 3 processos
        print(f"\n   Processo {i}:")
        print(f"     Número: {process.get('numero_processo', 'N/A')}")
        print(f"     Assunto: {process.get('assunto', 'N/A')}")
        print(f"     Classe: {process.get('classe_judicial', 'N/A')}")
        
        participants = process.get('participants', [])
        participants_count = process.get('participants_count', 0)
        
        if participants_count > 0:
            processes_with_participants += 1
            total_participants += participants_count
            print(f"     👥 Participantes: {participants_count}")
            
            # Mostra primeiros participantes
            for j, participant in enumerate(participants[:2], 1):  # Primeiros 2
                dados = participant.get('dados', {})
                tipo = participant.get('tipo', 'N/A')
                nome = dados.get('nome', 'N/A')
                cpf = dados.get('cpf', 'N/A')
                print(f"       {j}. [{tipo}] {nome} - {cpf}")
            
            if len(participants) > 2:
                print(f"       ... e mais {len(participants) - 2} participantes")
        else:
            print(f"     👥 Participantes: Nenhum encontrado")
    
    print(f"\n📈 ESTATÍSTICAS:")
    print(f"   Processos com participantes: {processes_with_participants}/{len(processes)}")
    print(f"   Total de participantes nos processos: {total_participants}")
    
    # Verifica se a funcionalidade está funcionando
    if participants_summary and participants_summary.get('total', 0) > 0:
        print(f"\n✅ FUNCIONALIDADE FUNCIONANDO CORRETAMENTE!")
        print(f"   - Endpoint /api/search-participants está ativo")
        print(f"   - Extração de participantes está funcionando")
        print(f"   - Dados estruturados estão sendo retornados")
    else:
        print(f"\n⚠️  ATENÇÃO: Nenhum participante foi extraído")
        print(f"   - Verifique se há processos de precatório na base")
        print(f"   - Verifique se a extração está funcionando corretamente")

def save_test_result(result):
    """Salva o resultado do teste em arquivo"""
    
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"test_precatorio_result_{timestamp}.json"
        
        # Remove dados desnecessários para reduzir tamanho
        result_copy = result.copy()
        
        # Limita processos para reduzir tamanho
        if 'processes' in result_copy and len(result_copy['processes']) > 3:
            result_copy['processes'] = result_copy['processes'][:3]
            result_copy['_note'] = "Apenas primeiros 3 processos salvos para reduzir tamanho"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result_copy, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Resultado salvo em: {filename}")
        
    except Exception as e:
        print(f"\n⚠️  Erro ao salvar resultado: {e}")

def main():
    """Função principal"""
    
    print("🚀 Iniciando teste de busca por precatório...")
    
    success = test_precatorio_search()
    
    print("\n" + "="*80)
    if success:
        print("✅ TESTE CONCLUÍDO COM SUCESSO!")
        print("💡 A funcionalidade de busca por precatório com participantes está funcionando!")
    else:
        print("❌ TESTE FALHOU!")
        print("💡 Verifique os logs acima para identificar o problema")
    print("="*80)

if __name__ == '__main__':
    main()

