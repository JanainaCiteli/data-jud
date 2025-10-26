#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste da lógica do servidor web
"""

import requests
import json

def test_server_logic():
    """Testa a lógica do servidor web"""
    
    print("="*80)
    print("TESTE: Lógica do Servidor Web")
    print("="*80)
    
    # Testa se o servidor está rodando
    try:
        response = requests.get("http://localhost:5000/api/status", timeout=5)
        if response.status_code != 200:
            print("ERRO: Servidor não está rodando")
            return False
        print("SUCESSO: Servidor está rodando")
    except Exception as e:
        print(f"ERRO: Não foi possível conectar ao servidor: {e}")
        return False
    
    # Testa busca por precatório
    print(f"\nTestando busca por 'precatório'...")
    
    search_data = {
        "type": "keywords",
        "query": "precatório",
        "size": 3,
        "extract_participants": True
    }
    
    try:
        response = requests.post(
            "http://localhost:5000/api/search-participants",
            json=search_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"SUCESSO: Busca executada")
            print(f"Total de processos: {result.get('total', 0)}")
            print(f"Total de participantes: {result.get('participants_summary', {}).get('total', 0)}")
            
            processes = result.get('processes', [])
            if processes:
                print(f"\nAnalisando primeiro processo:")
                first_process = processes[0]
                print(f"  Número: {first_process.get('numero_processo', 'N/A')}")
                print(f"  Assunto: {first_process.get('assunto', 'N/A')}")
                print(f"  Participantes count: {first_process.get('participants_count', 0)}")
                
                participants = first_process.get('participants', [])
                print(f"  Participantes array length: {len(participants)}")
                
                if participants:
                    print(f"  Primeiros 3 participantes:")
                    for i, p in enumerate(participants[:3], 1):
                        dados = p.get('dados', {})
                        tipo = p.get('tipo', 'N/A')
                        nome = dados.get('nome', 'N/A')
                        cpf = dados.get('cpf', 'N/A')
                        print(f"    {i}. [{tipo}] {nome} - {cpf}")
                else:
                    print(f"  PROBLEMA: Array de participantes está vazio!")
                    
                    # Debug: verifica se há dados brutos
                    print(f"  Debug - campos disponíveis no processo:")
                    for key, value in first_process.items():
                        if key not in ['participants', 'participants_count']:
                            if isinstance(value, str) and len(value) > 50:
                                print(f"    {key}: {value[:50]}...")
                            else:
                                print(f"    {key}: {value}")
            
            # Salva resultado para análise
            with open('server_test_result.json', 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"\nResultado salvo em: server_test_result.json")
            
        else:
            print(f"ERRO na API: {response.status_code}")
            print(f"Resposta: {response.text}")
            
    except Exception as e:
        print(f"ERRO na requisição: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")

if __name__ == '__main__':
    test_server_logic()

