#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste para verificar se preserve_raw_data está funcionando
"""

import sys
import os

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from search_client_final import DataJudSearchClient

def test_preserve_raw():
    """Testa se preserve_raw_data está funcionando"""
    
    print("="*80)
    print("TESTE: preserve_raw_data")
    print("="*80)
    
    try:
        client = DataJudSearchClient()
        
        # Teste 1: Sem preserve_raw_data
        print("\nTeste 1: Sem preserve_raw_data")
        result1 = client.search_by_keywords("precatório", size=1, preserve_raw_data=False)
        
        if result1.get('hits'):
            first_hit = result1['hits'][0]
            has_raw = '_raw_source' in first_hit
            print(f"  Tem _raw_source: {has_raw}")
            print(f"  Campos: {list(first_hit.keys())}")
        
        # Teste 2: Com preserve_raw_data
        print("\nTeste 2: Com preserve_raw_data")
        result2 = client.search_by_keywords("precatório", size=1, preserve_raw_data=True)
        
        if result2.get('hits'):
            first_hit = result2['hits'][0]
            has_raw = '_raw_source' in first_hit
            print(f"  Tem _raw_source: {has_raw}")
            print(f"  Campos: {list(first_hit.keys())}")
            
            if has_raw:
                raw_source = first_hit['_raw_source']
                print(f"  Campos em _raw_source: {list(raw_source.keys())}")
                
                # Verifica se tem movimentos
                movimentos = raw_source.get('movimentos', [])
                print(f"  Movimentos encontrados: {len(movimentos)}")
                
                if movimentos:
                    print(f"  Primeiro movimento: {movimentos[0].get('nome', 'N/A')}")
                    complementos = movimentos[0].get('complementosTabelados', [])
                    print(f"  Complementos no primeiro movimento: {len(complementos)}")
        
    except Exception as e:
        print(f"ERRO: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")

if __name__ == '__main__':
    test_preserve_raw()

