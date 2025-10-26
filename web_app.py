# -*- coding: utf-8 -*-
"""
Aplicação Web Frontend para DataJud API Client
Interface web moderna para visualizar e interagir com o projeto
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import sys
import os
from datetime import datetime, date
from typing import Dict, Any
import logging

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from src.search_client_final import DataJudSearchClient
    from src.search_engine_final import SearchFilters
    from src.exceptions import DataJudException
except ImportError:
    # Fallback para importações diretas
    from search_client_final import DataJudSearchClient
    from search_engine_final import SearchFilters
    from exceptions import DataJudException

app = Flask(__name__)
app.secret_key = 'datajud_web_app_secret_key_2024'

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cliente global para pesquisa
search_client = None

def init_search_client():
    """Inicializa o cliente de pesquisa"""
    global search_client
    try:
        search_client = DataJudSearchClient()
        logger.info("Cliente de pesquisa inicializado com sucesso")
        return True
    except Exception as e:
        logger.error(f"Erro ao inicializar cliente: {e}")
        return False

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard principal"""
    return render_template('dashboard.html')

@app.route('/search')
def search_page():
    """Página de pesquisa"""
    return render_template('search.html')

@app.route('/statistics')
def statistics_page():
    """Página de estatísticas"""
    return render_template('statistics.html')

@app.route('/about')
def about_page():
    """Página sobre o projeto"""
    return render_template('about.html')

@app.route('/api/status')
def api_status():
    """API: Status do sistema"""
    try:
        if not search_client:
            init_search_client()
        
        if search_client:
            # Testa conectividade básica
            trfs = search_client.base_client.get_available_trfs()
            return jsonify({
                'status': 'online',
                'trfs_available': len(trfs),
                'trfs_list': trfs,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'status': 'offline',
                'error': 'Cliente não inicializado',
                'timestamp': datetime.now().isoformat()
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        })

@app.route('/api/search', methods=['POST'])
def api_search():
    """API: Realizar pesquisa"""
    try:
        # Inicializa cliente se necessário
        if not search_client:
            if not init_search_client():
                return jsonify({
                    'error': 'Erro ao inicializar cliente de pesquisa',
                    'success': False
                }), 500
        
        # Obtém dados da requisição
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'Dados da requisição não fornecidos',
                'success': False
            }), 400
        
        # Extrai parâmetros com valores padrão
        search_type = data.get('type', 'keywords')
        query = data.get('query', '')
        trf = data.get('trf', None)
        size = int(data.get('size', 10))
        page = int(data.get('page', 1))
        extract_participants = data.get('extract_participants', True)
        
        # Para pesquisas com termos relacionados a precatórios, sempre preserva dados brutos para extrair participantes
        query_lower = query.lower() if query else ''
        precatorio_keywords = [
            'precatório', 'precatorio', 'exequente', 'credor', 'credora', 
            'beneficiário', 'beneficiária', 'execução', 'execucao',
            'cumprimento de sentença', 'cumprimento de sentenca'
        ]
        preserve_raw_data = any(keyword in query_lower for keyword in precatorio_keywords)
        
        # Se preservar dados brutos, automaticamente extrai participantes
        if preserve_raw_data:
            extract_participants = True
        
        # Validação básica
        if not query and search_type in ['keywords', 'judge', 'process_type', 'process_number']:
            return jsonify({
                'error': 'Consulta não fornecida',
                'success': False
            }), 400
        
        # Calcula offset para paginação
        from_offset = (page - 1) * size
        
        logger.info(f"Pesquisa: tipo={search_type}, query='{query}', trf={trf}, size={size}, page={page}, preserve_raw={preserve_raw_data}")
        
        # Executa pesquisa baseada no tipo
        result = None
        
        if search_type == 'keywords':
            result = search_client.search_by_keywords(
                query, trf=trf, size=size, from_offset=from_offset, preserve_raw_data=preserve_raw_data
            )
        elif search_type == 'date_range':
            start_date = data.get('start_date')
            end_date = data.get('end_date')
            if not start_date or not end_date:
                return jsonify({
                    'error': 'Datas de início e fim são obrigatórias',
                    'success': False
                }), 400
            result = search_client.search_by_date_range(
                start_date, end_date, trf=trf, size=size, from_offset=from_offset
            )
        elif search_type == 'judge':
            result = search_client.search_by_judge(
                query, trf=trf, size=size, from_offset=from_offset
            )
        elif search_type == 'process_type':
            result = search_client.search_by_process_type(
                query, trf=trf, size=size, from_offset=from_offset
            )
        elif search_type == 'process_number':
            result = search_client.search_by_process_number(query, trf=trf, preserve_raw_data=extract_participants)
        elif search_type == 'advanced':
            # Pesquisa avançada com filtros
            filters = SearchFilters()
            
            if data.get('start_date') and data.get('end_date'):
                filters.add_date_range(data['start_date'], data['end_date'])
            if data.get('process_type'):
                filters.add_process_type(data['process_type'])
            if data.get('judge'):
                filters.add_judge(data['judge'])
            if data.get('keywords'):
                filters.add_keywords(data['keywords'].split(','))
            if data.get('status'):
                filters.add_status(data['status'])
            
            result = search_client.advanced_search(
                filters, trf=trf, size=size, from_offset=from_offset
            )
        else:
            return jsonify({
                'error': f'Tipo de pesquisa inválido: {search_type}',
                'success': False
            }), 400
        
        # Verifica se a pesquisa foi bem-sucedida
        if result is None:
            return jsonify({
                'error': 'Erro interno na pesquisa',
                'success': False
            }), 500
        
        # Extrai participantes se preserve_raw_data foi ativado
        if preserve_raw_data and extract_participants and result.get('hits'):
            try:
                from test_participantes import ParticipantExtractionTest
                participant_tester = ParticipantExtractionTest()
                
                all_participants = []
                
                for hit in result.get('hits', []):
                    hit['participants'] = []
                    hit['participants_count'] = 0
                    
                    raw_source = hit.get('_raw_source')
                    if raw_source:
                        # Tenta extrair participantes usando a função normal
                        participants = participant_tester._extract_participants(raw_source)
                        
                        # Se não encontrou participantes, tenta extrair de forma mais ampla
                        if not participants:
                            participants = participant_tester._extract_participants_enhanced(raw_source)
                        
                        all_participants.extend(participants)
                        hit['participants'] = participants
                        hit['participants_count'] = len(participants)
                
                # Cria resumo de participantes
                if all_participants:
                    participants_by_type = {}
                    for p in all_participants:
                        tipo = p.get('tipo', 'OUTROS')
                        if tipo not in participants_by_type:
                            participants_by_type[tipo] = []
                        participants_by_type[tipo].append(p)
                    
                    result['participants_summary'] = {
                        'total': len(all_participants),
                        'by_type': {tipo: len(lista) for tipo, lista in participants_by_type.items()},
                        'details': participants_by_type,
                        'unique_names': list(set([
                            p.get('dados', {}).get('nome', '') 
                            for p in all_participants 
                            if p.get('dados', {}).get('nome', '')
                        ]))
                    }
            except Exception as e:
                logger.warning(f"Erro ao extrair participantes: {e}")
        
        # Adiciona informações de paginação
        if 'total' in result:
            result['current_page'] = page
            result['page_size'] = size
            result['total_pages'] = (result.get('total', 0) + size - 1) // size
            result['success'] = True
            
            # Mapeia 'hits' para 'processes' para compatibilidade com frontend
            if 'hits' in result and 'processes' not in result:
                result['processes'] = result['hits']
        
        logger.info(f"Pesquisa concluída: {result.get('total', 0)} resultados")
        return jsonify(result)
        
    except DataJudException as e:
        logger.error(f"Erro do DataJud: {e}")
        return jsonify({
            'error': f'Erro do DataJud: {e}',
            'success': False
        }), 500
    except Exception as e:
        logger.error(f"Erro interno na pesquisa: {e}")
        return jsonify({
            'error': f'Erro interno: {e}',
            'success': False
        }), 500

@app.route('/api/search-participants', methods=['POST'])
def api_search_participants():
    """API: Realizar pesquisa e extrair participantes"""
    try:
        # Inicializa cliente se necessário
        if not search_client:
            if not init_search_client():
                return jsonify({
                    'error': 'Erro ao inicializar cliente de pesquisa',
                    'success': False
                }), 500
        
        # Obtém dados da requisição
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'Dados da requisição não fornecidos',
                'success': False
            }), 400
        
        # Extrai parâmetros com valores padrão
        search_type = data.get('type', 'keywords')
        query = data.get('query', '')
        trf = data.get('trf', None)
        size = int(data.get('size', 10))
        page = int(data.get('page', 1))
        extract_participants = data.get('extract_participants', True)
        
        # Validação básica
        if not query and search_type in ['keywords', 'judge', 'process_type', 'process_number']:
            return jsonify({
                'error': 'Consulta não fornecida',
                'success': False
            }), 400
        
        # Calcula offset para paginação
        from_offset = (page - 1) * size
        
        logger.info(f"Pesquisa com extração de participantes: tipo={search_type}, query='{query}', trf={trf}, size={size}, page={page}")
        
        # Executa pesquisa baseada no tipo
        result = None
        
        if search_type == 'keywords':
            result = search_client.search_by_keywords(
                query, trf=trf, size=size, from_offset=from_offset, preserve_raw_data=extract_participants
            )
        elif search_type == 'date_range':
            start_date = data.get('start_date')
            end_date = data.get('end_date')
            if not start_date or not end_date:
                return jsonify({
                    'error': 'Datas de início e fim são obrigatórias',
                    'success': False
                }), 400
            result = search_client.search_by_date_range(
                start_date, end_date, trf=trf, size=size, from_offset=from_offset
            )
        elif search_type == 'judge':
            result = search_client.search_by_judge(
                query, trf=trf, size=size, from_offset=from_offset
            )
        elif search_type == 'process_type':
            result = search_client.search_by_process_type(
                query, trf=trf, size=size, from_offset=from_offset
            )
        elif search_type == 'process_number':
            result = search_client.search_by_process_number(query, trf=trf, preserve_raw_data=extract_participants)
        elif search_type == 'advanced':
            # Pesquisa avançada com filtros
            filters = SearchFilters()
            
            if data.get('start_date') and data.get('end_date'):
                filters.add_date_range(data['start_date'], data['end_date'])
            if data.get('process_type'):
                filters.add_process_type(data['process_type'])
            if data.get('judge'):
                filters.add_judge(data['judge'])
            if data.get('keywords'):
                filters.add_keywords(data['keywords'].split(','))
            if data.get('status'):
                filters.add_status(data['status'])
            
            result = search_client.advanced_search(
                filters, trf=trf, size=size, from_offset=from_offset
            )
        else:
            return jsonify({
                'error': f'Tipo de pesquisa inválido: {search_type}',
                'success': False
            }), 400
        
        # Verifica se a pesquisa foi bem-sucedida
        if result is None:
            return jsonify({
                'error': 'Erro interno na pesquisa',
                'success': False
            }), 500
        
        # Extrai participantes se solicitado
        participants_summary = {}
        if extract_participants and result.get('hits'):
            from test_participantes import ParticipantExtractionTest
            participant_tester = ParticipantExtractionTest()
            
            # Extrai participantes de cada processo encontrado
            processes_with_participants = []
            all_participants = []
            
            for i, hit in enumerate(result.get('hits', [])):
                process_number = hit.get('numero_processo', '')
                trf_process = hit.get('trf', 'trf1').lower()
                
                # Inicializa campos de participantes
                hit['participants'] = []
                hit['participants_count'] = 0
                
                if process_number and process_number != 'N/A':
                    try:
                        # Verifica se há dados brutos preservados
                        raw_source = hit.get('_raw_source')
                        
                        if raw_source:
                            # Usa dados brutos para extrair participantes
                            participants = participant_tester._extract_participants(raw_source)
                            all_participants.extend(participants)
                            
                            # Adiciona informações de participantes ao hit
                            hit['participants'] = participants
                            hit['participants_count'] = len(participants)
                        else:
                            # Fallback: faz busca individual (menos eficiente)
                            participant_result = participant_tester.test_process_structure(
                                process_number=process_number,
                                trf=trf_process
                            )
                            
                            if participant_result.get('success'):
                                participants = participant_result.get('participants', [])
                                all_participants.extend(participants)
                                
                                # Adiciona informações de participantes ao hit
                                hit['participants'] = participants
                                hit['participants_count'] = len(participants)
                            else:
                                hit['participants'] = []
                                hit['participants_count'] = 0
                    
                    except Exception as e:
                        logger.warning(f"Erro ao extrair participantes do processo {process_number}: {e}")
                        hit['participants'] = []
                        hit['participants_count'] = 0
            
            # Agrupa participantes por tipo
            participants_by_type = {}
            for p in all_participants:
                tipo = p.get('tipo', 'OUTROS')
                if tipo not in participants_by_type:
                    participants_by_type[tipo] = []
                participants_by_type[tipo].append(p)
            
            # Cria resumo de participantes
            participants_summary = {
                'total': len(all_participants),
                'by_type': {tipo: len(lista) for tipo, lista in participants_by_type.items()},
                'details': participants_by_type,
                'unique_names': list(set([
                    p.get('dados', {}).get('nome', '') 
                    for p in all_participants 
                    if p.get('dados', {}).get('nome', '')
                ]))
            }
        
        # Adiciona informações de paginação e participantes
        if 'total' in result:
            result['current_page'] = page
            result['page_size'] = size
            result['total_pages'] = (result.get('total', 0) + size - 1) // size
            result['success'] = True
            result['participants_summary'] = participants_summary if extract_participants else None
            
            # Mapeia 'hits' para 'processes' para compatibilidade com frontend
            if 'hits' in result and 'processes' not in result:
                result['processes'] = result['hits']
        
        logger.info(f"Pesquisa concluída: {result.get('total', 0)} resultados, {participants_summary.get('total', 0)} participantes")
        return jsonify(result)
        
    except DataJudException as e:
        logger.error(f"Erro do DataJud: {e}")
        return jsonify({
            'error': f'Erro do DataJud: {e}',
            'success': False
        }), 500
    except Exception as e:
        logger.error(f"Erro interno na pesquisa: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'error': f'Erro interno: {e}',
            'success': False
        }), 500

@app.route('/api/statistics')
def api_statistics():
    """API: Obter estatísticas"""
    try:
        if not search_client:
            init_search_client()
        
        trf = request.args.get('trf', None)
        stats = search_client.get_search_statistics(trf=trf)
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({'error': f'Erro ao obter estatísticas: {e}'}), 500

@app.route('/api/trfs')
def api_trfs():
    """API: Listar TRFs disponíveis"""
    try:
        if not search_client:
            init_search_client()
        
        trfs = search_client.base_client.get_available_trfs()
        trf_info = []
        
        for trf in trfs:
            endpoint = search_client.base_client.get_trf_endpoint(trf)
            trf_info.append({
                'id': trf,
                'name': trf.upper(),
                'endpoint': endpoint
            })
        
        return jsonify({'trfs': trf_info})
        
    except Exception as e:
        return jsonify({'error': f'Erro ao listar TRFs: {e}'}), 500

@app.route('/api/process/<process_id>')
def api_process_details(process_id):
    """API: Obter detalhes de um processo"""
    try:
        if not search_client:
            init_search_client()
        
        trf = request.args.get('trf', 'trf1')
        details = search_client.get_process_details(process_id, trf)
        
        return jsonify(details)
        
    except Exception as e:
        return jsonify({'error': f'Erro ao obter detalhes: {e}'}), 500

@app.errorhandler(404)
def not_found(error):
    """Página não encontrada"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Erro interno do servidor"""
    return render_template('500.html'), 500

@app.route('/api/test-exequentes')
def api_test_exequentes():
    """API: Testar extração de EXEQUENTES"""
    try:
        if not search_client:
            init_search_client()
        
        process_number = request.args.get('process_number', '10039215520184013200')
        trf = request.args.get('trf', 'trf1')
        
        # Executa o teste
        result = search_client.search_engine.test_extract_exequentes(process_number, trf)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Erro no teste de EXEQUENTES: {e}")
        return jsonify({
            'error': f'Erro no teste: {e}',
            'success': False
        }), 500

if __name__ == '__main__':
    # Inicializa o cliente de pesquisa
    init_search_client()
    
    # Executa a aplicação
    app.run(debug=True, host='0.0.0.0', port=5000)