#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste específico para o processo 10007603720184013200
Verifica por que os 152 participantes não estão sendo exibidos no frontend
"""

import sys
import os
import json
import requests
from datetime import datetime

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from test_participantes import ParticipantExtractionTest

def test_specific_process():
    """Testa o processo específico 10007603720184013200"""
    
    process_number = "10007603720184013200"
    trf = "trf1"
    
    print("="*80)
    print(f"TESTE ESPECÍFICO: Processo {process_number}")
    print("="*80)
    
    # Teste 1: Extração direta de participantes
    print("\nTESTE 1: Extração Direta de Participantes")
    print("-" * 50)
    
    try:
        tester = ParticipantExtractionTest()
        result = tester.test_process_structure(process_number, trf)
        
        if result.get('success'):
            participants = result.get('participants', [])
            print(f"✅ Processo encontrado!")
            print(f"📊 Total de participantes extraídos: {len(participants)}")
            
            if participants:
                print(f"\n👥 PRIMEIROS 5 PARTICIPANTES:")
                for i, p in enumerate(participants[:5], 1):
                    dados = p.get('dados', {})
                    tipo = p.get('tipo', 'N/A')
                    nome = dados.get('nome', 'N/A')
                    cpf = dados.get('cpf', 'N/A')
                    print(f"   {i}. [{tipo}] {nome} - {cpf}")
                
                if len(participants) > 5:
                    print(f"   ... e mais {len(participants) - 5} participantes")
            else:
                print("⚠️  Nenhum participante extraído!")
                
            # Salva resultado detalhado
            save_detailed_result(result, "direct_extraction")
            
        else:
            print(f"❌ Erro na extração: {result.get('error', 'Erro desconhecido')}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste direto: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return False
    
    # Teste 2: Via API do portal
    print(f"\n🌐 TESTE 2: Via API do Portal")
    print("-" * 50)
    
    try:
        # Testa se o servidor está rodando
        response = requests.get("http://localhost:5000/api/status", timeout=5)
        if response.status_code != 200:
            print("❌ Servidor não está rodando")
            print("💡 Execute: python web_app.py")
            return False
        
        print("✅ Servidor está rodando")
        
        # Busca o processo específico
        search_data = {
            "type": "process_number",
            "query": process_number,
            "extract_participants": True
        }
        
        print(f"🔍 Buscando processo via API...")
        response = requests.post(
            "http://localhost:5000/api/search-participants",
            json=search_data,
            timeout=30
        )
        
        if response.status_code == 200:
            api_result = response.json()
            print(f"✅ Busca via API executada com sucesso")
            
            # Analisa resultado da API
            analyze_api_result(api_result, process_number)
            
            # Salva resultado da API
            save_detailed_result(api_result, "api_search")
            
        else:
            print(f"❌ Erro na API: {response.status_code}")
            print(f"Resposta: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro na requisição à API: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro no teste da API: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return False
    
    # Teste 3: Busca por palavras-chave
    print(f"\n🔍 TESTE 3: Busca por Palavras-chave")
    print("-" * 50)
    
    try:
        search_data = {
            "type": "keywords",
            "query": "precatório",
            "size": 20,
            "extract_participants": True
        }
        
        print(f"🔍 Buscando por 'precatório'...")
        response = requests.post(
            "http://localhost:5000/api/search-participants",
            json=search_data,
            timeout=30
        )
        
        if response.status_code == 200:
            keyword_result = response.json()
            print(f"✅ Busca por palavras-chave executada")
            
            # Verifica se o processo está nos resultados
            processes = keyword_result.get('processes', keyword_result.get('hits', []))
            target_process = None
            
            for process in processes:
                if process.get('numero_processo') == process_number:
                    target_process = process
                    break
            
            if target_process:
                print(f"✅ Processo encontrado na busca por palavras-chave!")
                participants_count = target_process.get('participants_count', 0)
                participants = target_process.get('participants', [])
                
                print(f"📊 Participantes no resultado da API: {participants_count}")
                print(f"📊 Participantes na lista: {len(participants)}")
                
                if participants_count > 0:
                    print(f"✅ Participantes estão sendo retornados pela API!")
                else:
                    print(f"⚠️  Participantes não estão sendo retornados pela API")
                    
            else:
                print(f"⚠️  Processo não encontrado na busca por palavras-chave")
                print(f"💡 Pode ser que o processo não contenha a palavra 'precatório'")
            
            # Salva resultado da busca por palavras-chave
            save_detailed_result(keyword_result, "keyword_search")
            
        else:
            print(f"❌ Erro na busca por palavras-chave: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro no teste de palavras-chave: {e}")
    
    return True

def analyze_api_result(api_result, process_number):
    """Analisa o resultado da API"""
    
    print(f"\n📊 ANÁLISE DO RESULTADO DA API:")
    print(f"   Total de processos: {api_result.get('total', 0)}")
    
    processes = api_result.get('processes', api_result.get('hits', []))
    print(f"   Processos retornados: {len(processes)}")
    
    # Procura o processo específico
    target_process = None
    for process in processes:
        if process.get('numero_processo') == process_number:
            target_process = process
            break
    
    if target_process:
        print(f"✅ Processo {process_number} encontrado nos resultados da API")
        
        participants_count = target_process.get('participants_count', 0)
        participants = target_process.get('participants', [])
        
        print(f"   Participantes count: {participants_count}")
        print(f"   Participantes array length: {len(participants)}")
        
        if participants_count > 0 and len(participants) > 0:
            print(f"✅ Participantes estão sendo retornados corretamente!")
            
            # Mostra primeiros participantes
            print(f"\n👥 PRIMEIROS 3 PARTICIPANTES DA API:")
            for i, p in enumerate(participants[:3], 1):
                dados = p.get('dados', {})
                tipo = p.get('tipo', 'N/A')
                nome = dados.get('nome', 'N/A')
                cpf = dados.get('cpf', 'N/A')
                print(f"   {i}. [{tipo}] {nome} - {cpf}")
                
        elif participants_count > 0 and len(participants) == 0:
            print(f"⚠️  PROBLEMA: participants_count > 0 mas participants array está vazio!")
            
        elif participants_count == 0 and len(participants) > 0:
            print(f"⚠️  PROBLEMA: participants array tem dados mas participants_count = 0!")
            
        else:
            print(f"⚠️  PROBLEMA: Nenhum participante sendo retornado pela API!")
            
    else:
        print(f"❌ Processo {process_number} NÃO encontrado nos resultados da API")
    
    # Analisa resumo de participantes
    participants_summary = api_result.get('participants_summary', {})
    if participants_summary:
        print(f"\n📈 RESUMO DE PARTICIPANTES DA API:")
        print(f"   Total: {participants_summary.get('total', 0)}")
        print(f"   Por tipo: {participants_summary.get('by_type', {})}")
        print(f"   Nomes únicos: {len(participants_summary.get('unique_names', []))}")

def save_detailed_result(result, test_type):
    """Salva resultado detalhado em arquivo"""
    
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"test_specific_process_{test_type}_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"💾 Resultado {test_type} salvo em: {filename}")
        
    except Exception as e:
        print(f"⚠️  Erro ao salvar resultado {test_type}: {e}")

def main():
    """Função principal"""
    
    print("Iniciando teste específico do processo 10007603720184013200...")
    
    success = test_specific_process()
    
    print("\n" + "="*80)
    if success:
        print("✅ TESTE CONCLUÍDO!")
        print("💡 Verifique os arquivos JSON gerados para análise detalhada")
    else:
        print("❌ TESTE FALHOU!")
        print("💡 Verifique os logs acima para identificar o problema")
    print("="*80)

if __name__ == '__main__':
    main()
