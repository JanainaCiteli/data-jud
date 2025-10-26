#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste simplificado para o processo 10007603720184013200
"""

import sys
import os
import json
import requests
from datetime import datetime

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from test_participantes import ParticipantExtractionTest

def test_process():
    """Testa o processo específico"""
    
    process_number = "10007603720184013200"
    trf = "trf1"
    
    print("="*80)
    print(f"TESTE: Processo {process_number}")
    print("="*80)
    
    # Teste 1: Extração direta
    print("\nTESTE 1: Extração Direta de Participantes")
    print("-" * 50)
    
    try:
        tester = ParticipantExtractionTest()
        result = tester.test_process_structure(process_number, trf)
        
        if result.get('success'):
            participants = result.get('participants', [])
            print(f"SUCESSO: Processo encontrado!")
            print(f"Total de participantes extraídos: {len(participants)}")
            
            if participants:
                print(f"\nPRIMEIROS 5 PARTICIPANTES:")
                for i, p in enumerate(participants[:5], 1):
                    dados = p.get('dados', {})
                    tipo = p.get('tipo', 'N/A')
                    nome = dados.get('nome', 'N/A')
                    cpf = dados.get('cpf', 'N/A')
                    print(f"   {i}. [{tipo}] {nome} - {cpf}")
                
                if len(participants) > 5:
                    print(f"   ... e mais {len(participants) - 5} participantes")
            else:
                print("AVISO: Nenhum participante extraído!")
                
            # Salva resultado
            save_result(result, "direct_extraction")
            
        else:
            print(f"ERRO na extração: {result.get('error', 'Erro desconhecido')}")
            return False
            
    except Exception as e:
        print(f"ERRO no teste direto: {e}")
        return False
    
    # Teste 2: Via API
    print(f"\nTESTE 2: Via API do Portal")
    print("-" * 50)
    
    try:
        # Verifica se servidor está rodando
        response = requests.get("http://localhost:5000/api/status", timeout=5)
        if response.status_code != 200:
            print("ERRO: Servidor não está rodando")
            print("Execute: python web_app.py")
            return False
        
        print("SUCESSO: Servidor está rodando")
        
        # Busca o processo
        search_data = {
            "type": "process_number",
            "query": process_number,
            "extract_participants": True
        }
        
        print(f"Buscando processo via API...")
        response = requests.post(
            "http://localhost:5000/api/search-participants",
            json=search_data,
            timeout=30
        )
        
        if response.status_code == 200:
            api_result = response.json()
            print(f"SUCESSO: Busca via API executada")
            
            # Analisa resultado
            analyze_api_result(api_result, process_number)
            
            # Salva resultado
            save_result(api_result, "api_search")
            
        else:
            print(f"ERRO na API: {response.status_code}")
            print(f"Resposta: {response.text}")
            return False
            
    except Exception as e:
        print(f"ERRO na requisição à API: {e}")
        return False
    
    return True

def analyze_api_result(api_result, process_number):
    """Analisa o resultado da API"""
    
    print(f"\nANÁLISE DO RESULTADO DA API:")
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
        print(f"SUCESSO: Processo {process_number} encontrado nos resultados da API")
        
        participants_count = target_process.get('participants_count', 0)
        participants = target_process.get('participants', [])
        
        print(f"   Participants count: {participants_count}")
        print(f"   Participants array length: {len(participants)}")
        
        if participants_count > 0 and len(participants) > 0:
            print(f"SUCESSO: Participantes estão sendo retornados corretamente!")
            
            # Mostra primeiros participantes
            print(f"\nPRIMEIROS 3 PARTICIPANTES DA API:")
            for i, p in enumerate(participants[:3], 1):
                dados = p.get('dados', {})
                tipo = p.get('tipo', 'N/A')
                nome = dados.get('nome', 'N/A')
                cpf = dados.get('cpf', 'N/A')
                print(f"   {i}. [{tipo}] {nome} - {cpf}")
                
        elif participants_count > 0 and len(participants) == 0:
            print(f"PROBLEMA: participants_count > 0 mas participants array está vazio!")
            
        elif participants_count == 0 and len(participants) > 0:
            print(f"PROBLEMA: participants array tem dados mas participants_count = 0!")
            
        else:
            print(f"PROBLEMA: Nenhum participante sendo retornado pela API!")
            
    else:
        print(f"ERRO: Processo {process_number} NÃO encontrado nos resultados da API")
    
    # Analisa resumo
    participants_summary = api_result.get('participants_summary', {})
    if participants_summary:
        print(f"\nRESUMO DE PARTICIPANTES DA API:")
        print(f"   Total: {participants_summary.get('total', 0)}")
        print(f"   Por tipo: {participants_summary.get('by_type', {})}")
        print(f"   Nomes únicos: {len(participants_summary.get('unique_names', []))}")

def save_result(result, test_type):
    """Salva resultado em arquivo"""
    
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"test_simple_{test_type}_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"Resultado {test_type} salvo em: {filename}")
        
    except Exception as e:
        print(f"Erro ao salvar resultado {test_type}: {e}")

def main():
    """Função principal"""
    
    print("Iniciando teste do processo 10007603720184013200...")
    
    success = test_process()
    
    print("\n" + "="*80)
    if success:
        print("TESTE CONCLUÍDO!")
        print("Verifique os arquivos JSON gerados para análise detalhada")
    else:
        print("TESTE FALHOU!")
        print("Verifique os logs acima para identificar o problema")
    print("="*80)

if __name__ == '__main__':
    main()

