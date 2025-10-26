# -*- coding: utf-8 -*-
"""
Teste de Extração de Participantes - Versão com Dados Mock
Testa a extração de participantes com dados de exemplo
"""
import json
from datetime import datetime

# Dados mock baseados no schema fornecido
MOCK_PROCESS_DATA = {
    "id": "TRF1_CIVEL_G1_VARA_10039215520184013200",
    "tribunal": "TRF1",
    "numeroProcesso": "10039215520184013200",
    "dataAjuizamento": "2018-01-15T10:30:00Z",
    "grau": "G1",
    "nivelSigilo": 0,
    "formato": {
        "codigo": 1,
        "nome": "Eletrônico"
    },
    "sistema": {
        "codigo": 1,
        "nome": "PJe"
    },
    "classe": {
        "codigo": 1103,
        "nome": "Execução por Precatório"
    },
    "assuntos": [
        {
            "codigo": 1000,
            "nome": "Precatório"
        },
        {
            "codigo": 1001,
            "nome": "Execução de Precatório"
        }
    ],
    "orgaoJulgador": {
        "codigo": 12345,
        "nome": "1ª Vara Federal de Belém",
        "codigoMunicipioIBGE": 1501402
    },
    "movimentos": [
        {
            "codigo": 350,
            "nome": "Juntada de Documento",
            "dataHora": "2018-02-01T14:00:00Z",
            "complementosTabelados": [],
            "orgaoJulgador": {
                "codigoOrgao": 12345,
                "nomeOrgao": "1ª Vara Federal de Belém"
            }
        },
        {
            "codigo": 400,
            "nome": "Designação de Audiência",
            "dataHora": "2018-03-15T09:00:00Z",
            "complementosTabelados": [],
            "orgaoJulgador": {
                "codigoOrgao": 12345,
                "nomeOrgao": "1ª Vara Federal de Belém"
            }
        },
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
            ],
            "orgaoJulgador": {
                "codigoOrgao": 12345,
                "nomeOrgao": "1ª Vara Federal de Belém"
            }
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
            ],
            "orgaoJulgador": {
                "codigoOrgao": 12345,
                "nomeOrgao": "1ª Vara Federal de Belém"
            }
        },
        {
            "codigo": 700,
            "nome": "Juntada de Petição",
            "dataHora": "2018-06-05T10:15:00Z",
            "complementosTabelados": [
                {
                    "codigo": 300,
                    "descricao": "Exequente",
                    "nome": "MARIA OLIVEIRA COSTA - CPF: 987.654.321-00 (EXEQUENTE)",
                    "valor": 3
                }
            ],
            "orgaoJulgador": {
                "codigoOrgao": 12345,
                "nomeOrgao": "1ª Vara Federal de Belém"
            }
        },
        {
            "codigo": 800,
            "nome": "Julgamento",
            "dataHora": "2018-07-12T08:30:00Z",
            "complementosTabelados": [
                {
                    "codigo": 400,
                    "descricao": "Beneficiário",
                    "nome": "EMPRESA XYZ LTDA",
                    "valor": 4
                },
                {
                    "codigo": 401,
                    "descricao": "CNPJ do Beneficiário",
                    "nome": "12.345.678/0001-90",
                    "valor": "12.345.678/0001-90"
                }
            ],
            "orgaoJulgador": {
                "codigoOrgao": 12345,
                "nomeOrgao": "1ª Vara Federal de Belém"
            }
        },
        {
            "codigo": 900,
            "nome": "Intimação de Sentença",
            "dataHora": "2018-08-25T16:20:00Z",
            "complementosTabelados": [],
            "orgaoJulgador": {
                "codigoOrgao": 12345,
                "nomeOrgao": "1ª Vara Federal de Belém"
            }
        }
    ]
}


class ParticipantExtractionTestMock:
    """Classe para testar extração de participantes com dados mock"""
    
    def __init__(self):
        """Inicializa o teste"""
        print("Teste de Participantes (Mock) inicializado com sucesso")
    
    def test_process_structure(self, process_data: dict = None) -> dict:
        """
        Testa a estrutura completa de um processo
        
        Args:
            process_data: Dados do processo (padrão: MOCK_PROCESS_DATA)
            
        Returns:
            Dict com os dados do processo e informações de participantes
        """
        if process_data is None:
            process_data = MOCK_PROCESS_DATA
        
        print("=== TESTE DE ESTRUTURA DE PROCESSO (MOCK) ===")
        print(f"Processo: {process_data.get('numeroProcesso', 'N/A')}")
        print(f"TRF: {process_data.get('tribunal', 'N/A')}")
        
        try:
            # Extrai dados segundo o schema
            process_info = self._extract_process_data(process_data)
            
            # Extrai participantes
            participants = self._extract_participants(process_data)
            
            print(f"=== DADOS EXTRAÍDOS ===")
            print(f"ID: {process_info.get('id', 'N/A')}")
            print(f"Número do Processo: {process_info.get('numero_processo', 'N/A')}")
            print(f"Classe: {process_info.get('classe', {}).get('nome', 'N/A')}")
            print(f"Assuntos: {len(process_info.get('assuntos', []))}")
            print(f"Participantes: {len(participants)}")
            
            return {
                'success': True,
                'process_number': process_data.get('numeroProcesso', 'N/A'),
                'process_data': process_info,
                'participants': participants
            }
            
        except Exception as e:
            print(f"ERRO NO TESTE: {e}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'error': str(e),
                'process_number': process_data.get('numeroProcesso', 'N/A')
            }
    
    def _extract_process_data(self, source: dict) -> dict:
        """Extrai dados do processo segundo o schema"""
        return {
            'id': source.get('id', 'N/A'),
            'tribunal': source.get('tribunal', 'N/A'),
            'numero_processo': source.get('numeroProcesso', 'N/A'),
            'data_ajuizamento': source.get('dataAjuizamento', 'N/A'),
            'grau': source.get('grau', 'N/A'),
            'nivel_sigilo': source.get('nivelSigilo', 'N/A'),
            'formato': source.get('formato', {}),
            'sistema': source.get('sistema', {}),
            'classe': source.get('classe', {}),
            'assuntos': source.get('assuntos', []),
            'orgao_julgador': source.get('orgaoJulgador', {}),
            'movimentos': source.get('movimentos', [])
        }
    
    def _extract_participants(self, source: dict) -> list:
        """Extrai informações de participantes do processo"""
        participants = []
        
        # Extrair EXEQUENTES
        exequentes = self._extract_exequentes(source)
        participants.extend(exequentes)
        
        return participants
    
    def _extract_exequentes(self, source: dict) -> list:
        """Extrai EXEQUENTES (credores) dos movimentos processuais"""
        exequentes = []
        movimentos = source.get('movimentos', [])
        
        print(f"Analisando {len(movimentos)} movimentos para EXEQUENTES")
        
        for movimento in movimentos:
            if not isinstance(movimento, dict):
                continue
            
            # Busca em complementosTabelados
            complementos = movimento.get('complementosTabelados', [])
            
            for complemento in complementos:
                if not isinstance(complemento, dict):
                    continue
                
                # Extrai dados do complemento
                descricao = complemento.get('descricao', '')
                nome = complemento.get('nome', '')
                valor = complemento.get('valor', '')
                codigo = complemento.get('codigo', '')
                
                # Verifica se é informação de EXEQUENTE
                if self._is_exequente_info(descricao, nome, valor):
                    exequente_data = self._parse_exequente(descricao, nome, valor)
                    if exequente_data:
                        exequentes.append({
                            'tipo': 'EXEQUENTE',
                            'dados': exequente_data,
                            'movimento': movimento.get('nome', 'N/A'),
                            'data_movimento': movimento.get('dataHora', 'N/A'),
                            'complemento': {
                                'codigo': codigo,
                                'descricao': descricao,
                                'nome': nome
                            }
                        })
            
            # Busca no nome do movimento
            nome_movimento = movimento.get('nome', '')
            if 'exequente' in nome_movimento.lower():
                exequente_data = self._extract_from_text(nome_movimento)
                if exequente_data:
                    exequentes.append({
                        'tipo': 'EXEQUENTE',
                        'dados': exequente_data,
                        'movimento': nome_movimento,
                        'data_movimento': movimento.get('dataHora', 'N/A')
                    })
        
        print(f"EXEQUENTES encontrados: {len(exequentes)}")
        return exequentes
    
    def _is_exequente_info(self, descricao: str, nome: str, valor: str) -> bool:
        """Verifica se a informação é de um EXEQUENTE"""
        text = f"{descricao} {nome} {valor}".lower()
        
        keywords = ['exequente', 'credor', 'credora', 'beneficiário', 'beneficiária']
        
        for keyword in keywords:
            if keyword in text:
                return True
        
        if 'cpf:' in text or 'cpf' in text:
            return True
        
        return False
    
    def _parse_exequente(self, descricao: str, nome: str, valor: str) -> dict:
        """Extrai dados estruturados do EXEQUENTE"""
        import re
        
        text = f"{descricao} {nome} {valor}"
        
        exequente = {
            'nome': None,
            'cpf': None,
            'descricao': descricao.strip() if descricao else None,
            'tipo_pessoa': None
        }
        
        # Extrai CPF
        cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
        cpf_match = re.search(cpf_pattern, text)
        if cpf_match:
            exequente['cpf'] = cpf_match.group(1)
        
        # Extrai CNPJ
        cnpj_pattern = r'(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})'
        cnpj_match = re.search(cnpj_pattern, text)
        if cnpj_match:
            exequente['cpf'] = cnpj_match.group(1)
            exequente['tipo_pessoa'] = 'Jurídica'
        
        # Extrai nome
        name_patterns = [
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60}?)(?:[-–]|CPF|CNPJ|$)',
            r'EXEQUENTE[:\s]+([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60})',
            r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{3,}?)(?:\s*[-–]\s*CPF)',
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                nome_extraido = match.group(1).strip()
                if len(nome_extraido) > 5 and len(nome_extraido) < 100:
                    exequente['nome'] = nome_extraido
                    break
        
        # Se não encontrou nome específico, usa a descrição
        if not exequente['nome'] and descricao and len(descricao) > 10:
            exequente['nome'] = descricao.strip()
        
        # Define tipo de pessoa
        if not exequente['tipo_pessoa']:
            if exequente['cpf'] and len(exequente['cpf']) > 14:
                exequente['tipo_pessoa'] = 'Jurídica'
            else:
                exequente['tipo_pessoa'] = 'Física'
        
        return exequente if exequente['nome'] or exequente['cpf'] else None
    
    def _extract_from_text(self, text: str) -> dict:
        """Extrai dados de EXEQUENTE de um texto genérico"""
        import re
        
        exequente = {
            'nome': None,
            'cpf': None,
            'tipo_pessoa': None,
            'descricao': text
        }
        
        cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
        cpf_match = re.search(cpf_pattern, text)
        if cpf_match:
            exequente['cpf'] = cpf_match.group(1)
        
        name_pattern = r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60}?)(?:[-–]|CPF|$)'
        name_match = re.search(name_pattern, text)
        if name_match:
            exequente['nome'] = name_match.group(1).strip()
        
        if not exequente['nome']:
            exequente['nome'] = text[:80] if len(text) > 10 else None
        
        return exequente if exequente['nome'] else None
    
    def run_comprehensive_test(self, process_data: dict = None):
        """Executa teste completo"""
        print("="*80)
        print("TESTE COMPLETO DE EXTRAÇÃO DE PARTICIPANTES (MOCK)")
        print("="*80)
        
        result = self.test_process_structure(process_data)
        
        if result.get('success'):
            print("")
            print("="*80)
            print("RESULTADOS DO TESTE")
            print("="*80)
            
            process_info = result.get('process_data', {})
            print("")
            print("DADOS DO PROCESSO:")
            print(f"  ID: {process_info.get('id', 'N/A')}")
            print(f"  Número: {process_info.get('numero_processo', 'N/A')}")
            print(f"  Tribunal: {process_info.get('tribunal', 'N/A')}")
            print(f"  Classe: {process_info.get('classe', {}).get('nome', 'N/A')}")
            print(f"  Assuntos: {len(process_info.get('assuntos', []))}")
            print(f"  Movimentos: {len(process_info.get('movimentos', []))}")
            
            participants = result.get('participants', [])
            print("")
            print("PARTICIPANTES ENCONTRADOS:")
            print(f"  Total: {len(participants)}")
            
            # Agrupa por tipo
            participantes_por_tipo = {}
            for p in participants:
                tipo = p.get('tipo', 'OUTROS')
                if tipo not in participantes_por_tipo:
                    participantes_por_tipo[tipo] = []
                participantes_por_tipo[tipo].append(p)
            
            # Exibe por tipo
            for tipo, lista in participantes_por_tipo.items():
                print("")
                print(f"{tipo} ({len(lista)}):")
                for i, p in enumerate(lista, 1):
                    dados = p.get('dados', {})
                    nome = dados.get('nome', 'N/A')
                    cpf = dados.get('cpf', 'N/A')
                    tipo_pessoa = dados.get('tipo_pessoa', 'N/A')
                    print(f"  {i}. {nome}")
                    print(f"     CPF/CNPJ: {cpf}")
                    print(f"     Tipo: {tipo_pessoa}")
                    print(f"     Movimento: {p.get('movimento', 'N/A')}")
                    print("")
            
            # Salva resultado
            self._save_results(result)
        else:
            print("")
            print("ERRO NO TESTE:")
            print(f"  {result.get('error', 'Erro desconhecido')}")
        
        print("")
        print("="*80)
        print("TESTE CONCLUÍDO")
        print("="*80)
    
    def _save_results(self, result: dict):
        """Salva resultados em arquivo JSON"""
        try:
            filename = f"test_result_mock_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            print(f"Resultado salvo em: {filename}")
        except Exception as e:
            print(f"Erro ao salvar resultado: {e}")


def main():
    """Função principal"""
    try:
        test = ParticipantExtractionTestMock()
        test.run_comprehensive_test()
    except Exception as e:
        print(f"Erro no teste principal: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")


if __name__ == '__main__':
    main()


