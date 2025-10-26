#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste com dados mock para verificar a lógica de extração
"""

import sys
import os

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from test_participantes import ParticipantExtractionTest

def test_mock_data():
    """Testa a lógica com dados mock"""
    
    print("="*80)
    print("TESTE: Lógica de Extração com Dados Mock")
    print("="*80)
    
    # Dados mock baseados no arquivo de teste
    mock_source = {
        "id": "TRF1_CIVEL_G1_VARA_10039215520184013200",
        "tribunal": "TRF1",
        "numeroProcesso": "10039215520184013200",
        "classe": {
            "codigo": 1103,
            "nome": "Execução por Precatório"
        },
        "movimentos": [
            {
                "codigo": 500,
                "nome": "Recebimento de Petição",
                "dataHora": "2018-04-10T11:30:00Z",
                "complementosTabelados": [
                    {
                        "codigo": 100,
                        "descricao": "Exequente",
                        "nome": "Nome do Exequente",
                        "valor": 1
                    },
                    {
                        "codigo": 101,
                        "descricao": "CPF do Exequente",
                        "nome": "123.456.789-00",
                        "valor": 2
                    }
                ]
            },
            {
                "codigo": 600,
                "nome": "Tramitação de Apelação",
                "dataHora": "2018-05-20T15:45:00Z",
                "complementosTabelados": [
                    {
                        "codigo": 200,
                        "descricao": "Exequente - JOÃO SILVA DOS SANTOS",
                        "nome": "Exequente",
                        "valor": 1
                    },
                    {
                        "codigo": 201,
                        "descricao": "CPF: 123.456.789-00",
                        "nome": "CPF",
                        "valor": "123.456.789-00"
                    }
                ]
            }
        ]
    }
    
    try:
        tester = ParticipantExtractionTest()
        
        # Testa extração de exequentes
        print("\nTestando extração de EXEQUENTES...")
        exequentes = tester._extract_exequentes(mock_source)
        print(f"EXEQUENTES encontrados: {len(exequentes)}")
        
        for i, ex in enumerate(exequentes, 1):
            dados = ex.get('dados', {})
            tipo = ex.get('tipo', 'N/A')
            nome = dados.get('nome', 'N/A')
            cpf = dados.get('cpf', 'N/A')
            print(f"   {i}. [{tipo}] {nome} - {cpf}")
        
        # Testa extração completa
        print(f"\nTestando extração completa...")
        participants = tester._extract_participants(mock_source)
        print(f"TOTAL de participantes: {len(participants)}")
        
        for i, p in enumerate(participants, 1):
            dados = p.get('dados', {})
            tipo = p.get('tipo', 'N/A')
            nome = dados.get('nome', 'N/A')
            cpf = dados.get('cpf', 'N/A')
            print(f"   {i}. [{tipo}] {nome} - {cpf}")
        
        # Testa função _is_exequente_info
        print(f"\nTestando detecção de EXEQUENTE...")
        test_cases = [
            ("Exequente", "Nome do Exequente", "1"),
            ("CPF do Exequente", "123.456.789-00", "2"),
            ("Exequente - JOÃO SILVA DOS SANTOS", "Exequente", "1"),
            ("CPF: 123.456.789-00", "CPF", "123.456.789-00"),
            ("Documento", "Recebimento", "1"),  # Não deve ser exequente
            ("Sistema", "PJe", "1")  # Não deve ser exequente
        ]
        
        for desc, nome, valor in test_cases:
            is_exequente = tester._is_exequente_info(desc, nome, valor)
            print(f"   '{desc}' + '{nome}' + '{valor}' -> {is_exequente}")
        
    except Exception as e:
        print(f"ERRO: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")

if __name__ == '__main__':
    test_mock_data()

