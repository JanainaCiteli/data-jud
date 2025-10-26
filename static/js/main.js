/**
 * DataJud API Client - Main JavaScript
 * Sistema de interações e funcionalidades do frontend
 */

// Configuração global
const DataJudApp = {
    config: {
        apiBaseUrl: '/api',
        refreshInterval: 30000,
        animationDuration: 300
    },
    
    // Inicialização
    init: function() {
        this.setupEventListeners();
        this.setupStatusIndicator();
        this.setupTooltips();
        this.setupFormValidation();
    },
    
    // Configurar event listeners
    setupEventListeners: function() {
        // Auto-refresh do status
        setInterval(() => {
            this.updateStatusIndicator();
        }, this.config.refreshInterval);
        
        // Formulários
        document.addEventListener('submit', this.handleFormSubmit.bind(this));
        
        // Botões de ação
        document.addEventListener('click', this.handleButtonClick.bind(this));
    },
    
    // Configurar indicador de status
    setupStatusIndicator: function() {
        this.updateStatusIndicator();
    },
    
    // Atualizar indicador de status
    updateStatusIndicator: function() {
        fetch(`${this.config.apiBaseUrl}/status`)
            .then(response => response.json())
            .then(data => {
                const indicator = document.getElementById('status-indicator');
                const statusText = document.getElementById('status-text');
                
                if (data.status === 'online') {
                    indicator.className = 'fas fa-circle text-success me-1';
                    statusText.textContent = 'Online';
                } else {
                    indicator.className = 'fas fa-circle text-warning me-1';
                    statusText.textContent = 'Offline';
                }
            })
            .catch(error => {
                const indicator = document.getElementById('status-indicator');
                const statusText = document.getElementById('status-text');
                indicator.className = 'fas fa-circle text-danger me-1';
                statusText.textContent = 'Erro';
            });
    },
    
    // Configurar tooltips
    setupTooltips: function() {
        // Inicializar tooltips do Bootstrap se disponível
        if (typeof bootstrap !== 'undefined') {
            const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
            tooltipTriggerList.map(function (tooltipTriggerEl) {
                return new bootstrap.Tooltip(tooltipTriggerEl);
            });
        }
    },
    
    // Configurar validação de formulários
    setupFormValidation: function() {
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            form.addEventListener('submit', function(event) {
                if (!form.checkValidity()) {
                    event.preventDefault();
                    event.stopPropagation();
                }
                form.classList.add('was-validated');
            });
        });
    },
    
    // Manipular submissão de formulários
    handleFormSubmit: function(event) {
        const form = event.target;
        if (form.id === 'search-form') {
            event.preventDefault();
            this.performSearch(form);
        }
    },
    
    // Manipular cliques em botões
    handleButtonClick: function(event) {
        const button = event.target.closest('button');
        if (!button) return;
        
        const action = button.getAttribute('data-action');
        if (action) {
            event.preventDefault();
            this.executeAction(action, button);
        }
    },
    
    // Executar ação
    executeAction: function(action, button) {
        switch(action) {
            case 'refresh':
                this.refreshData(button);
                break;
            case 'export':
                this.exportData(button);
                break;
            case 'test':
                this.testConnectivity(button);
                break;
            default:
                console.log('Ação não reconhecida:', action);
        }
    },
    
    // Realizar pesquisa
    performSearch: function(form) {
        const formData = new FormData(form);
        const searchData = Object.fromEntries(formData.entries());
        
        // Adicionar página atual
        searchData.page = 1;
        
        // Mostrar loading
        this.showLoading();
        
        fetch(`${this.config.apiBaseUrl}/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(searchData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                this.showError(data.error);
            } else {
                this.showResults(data);
            }
        })
        .catch(error => {
            this.showError('Erro na pesquisa: ' + error.message);
        });
    },
    
    // Mostrar loading
    showLoading: function() {
        const resultsDiv = document.getElementById('search-results');
        if (resultsDiv) {
            resultsDiv.innerHTML = `
                <div class="text-center py-5">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Pesquisando...</span>
                    </div>
                    <p class="mt-3 text-muted">Pesquisando...</p>
                </div>
            `;
        }
    },
    
    // Mostrar erro
    showError: function(message) {
        const resultsDiv = document.getElementById('search-results');
        if (resultsDiv) {
            resultsDiv.innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    ${message}
                </div>
            `;
        }
        
        // Mostrar toast de erro
        this.showToast('Erro', message, 'danger');
    },
    
    // Mostrar resultados
    showResults: function(data) {
        const resultsDiv = document.getElementById('search-results');
        if (!resultsDiv) return;
        
        if (!data.hits || data.hits.length === 0) {
            resultsDiv.innerHTML = `
                <div class="text-center text-muted py-5">
                    <i class="fas fa-search fa-3x mb-3"></i>
                    <p>Nenhum resultado encontrado</p>
                </div>
            `;
            return;
        }
        
        let html = `
            <div class="d-flex justify-content-between align-items-center mb-3">
                <h6>${data.total} resultado(s) encontrado(s)</h6>
                <small class="text-muted">Página ${data.current_page} de ${data.total_pages}</small>
            </div>
        `;
        
        data.hits.forEach((hit, index) => {
            html += `
                <div class="card mb-3 search-result-item">
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-8">
                                <h6 class="card-title">
                                    <i class="fas fa-file-alt me-2"></i>
                                    ${hit.numero_processo || 'N/A'}
                                </h6>
                                <p class="card-text">
                                    <strong>Assunto:</strong> ${hit.assunto || 'N/A'}<br>
                                    <strong>Classe:</strong> ${hit.classe_judicial || 'N/A'}<br>
                                    ${hit.data_distribuicao && hit.data_distribuicao !== 'N/A' ? 
                                        `<strong>Data Distribuição:</strong> ${hit.data_distribuicao}<br>` : 
                                        hit.ano_processo && hit.ano_processo !== 'N/A' ? 
                                            `<strong>Ano do Processo:</strong> ${hit.ano_processo}<br>` : ''}
                                    ${hit.data_autuacao && hit.data_autuacao !== 'N/A' ? 
                                        `<strong>Data Autuação:</strong> ${hit.data_autuacao}<br>` : ''}
                                    <strong>Valor da Causa:</strong> ${hit.valor_causa || 'N/A'}<br>
                                    <strong>Status:</strong> ${hit.status || 'N/A'}
                                    ${hit.magistrado && hit.magistrado !== 'N/A' ? 
                                        `<br><strong>Magistrado:</strong> <span class="magistrate-info">${hit.magistrado}</span>` : ''}
                                    ${hit.mais_informacoes && hit.mais_informacoes !== 'N/A' ? 
                                        `<br><strong>Mais Informações:</strong> <span class="more-info">${hit.mais_informacoes}</span>` : ''}
                                    ${hit.partes_processo && hit.partes_processo !== 'N/A' ? 
                                        `<br><strong>Partes:</strong> <span class="parties-info">${hit.partes_processo}</span>` : ''}
                                    ${hit.informacoes_extras && hit.informacoes_extras !== 'N/A' ? 
                                        `<br><strong>Informações extra:</strong> <span class="extra-info">${hit.informacoes_extras}</span>` : ''}
                                </p>
                            </div>
                            <div class="col-md-4 text-end">
                                <div class="badge bg-primary mb-2">
                                    Score: ${hit.score ? hit.score.toFixed(2) : 'N/A'}
                                </div><br>
                                <div class="badge bg-secondary">
                                    TRF: ${hit.trf || 'N/A'}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });
        
        // Paginação
        if (data.total_pages > 1) {
            html += this.generatePagination(data.current_page, data.total_pages);
        }
        
        resultsDiv.innerHTML = html;
    },
    
    // Gerar paginação
    generatePagination: function(currentPage, totalPages) {
        let html = '<nav><ul class="pagination justify-content-center">';
        
        // Botão anterior
        if (currentPage > 1) {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="DataJudApp.changePage(${currentPage - 1})">Anterior</a></li>`;
        }
        
        // Páginas
        for (let i = Math.max(1, currentPage - 2); i <= Math.min(totalPages, currentPage + 2); i++) {
            const active = i === currentPage ? 'active' : '';
            html += `<li class="page-item ${active}"><a class="page-link" href="#" onclick="DataJudApp.changePage(${i})">${i}</a></li>`;
        }
        
        // Botão próximo
        if (currentPage < totalPages) {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="DataJudApp.changePage(${currentPage + 1})">Próximo</a></li>`;
        }
        
        html += '</ul></nav>';
        return html;
    },
    
    // Mudar página
    changePage: function(page) {
        console.log('Mudando para página:', page);
        // Implementar mudança de página
    },
    
    // Atualizar dados
    refreshData: function(button) {
        const originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Atualizando...';
        button.disabled = true;
        
        // Simular atualização
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
            this.showToast('Sucesso', 'Dados atualizados com sucesso!', 'success');
        }, 2000);
    },
    
    // Exportar dados
    exportData: function(button) {
        this.showToast('Info', 'Funcionalidade de exportação será implementada na próxima versão', 'info');
    },
    
    // Testar conectividade
    testConnectivity: function(button) {
        const originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Testando...';
        button.disabled = true;
        
        fetch(`${this.config.apiBaseUrl}/status`)
            .then(response => response.json())
            .then(data => {
                if (data.status === 'online') {
                    this.showToast('Sucesso', 'Conexão testada com sucesso!', 'success');
                } else {
                    this.showToast('Erro', 'Falha na conexão: ' + (data.error || 'Erro desconhecido'), 'danger');
                }
            })
            .catch(error => {
                this.showToast('Erro', 'Erro no teste de conectividade: ' + error.message, 'danger');
            })
            .finally(() => {
                button.innerHTML = originalText;
                button.disabled = false;
            });
    },
    
    // Mostrar toast
    showToast: function(title, message, type = 'info') {
        const toastContainer = document.getElementById('toast-container') || this.createToastContainer();
        
        const toastId = 'toast-' + Date.now();
        const toastHtml = `
            <div id="${toastId}" class="toast" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="toast-header">
                    <i class="fas fa-${this.getToastIcon(type)} me-2 text-${type}"></i>
                    <strong class="me-auto">${title}</strong>
                    <button type="button" class="btn-close" data-bs-dismiss="toast"></button>
                </div>
                <div class="toast-body">
                    ${message}
                </div>
            </div>
        `;
        
        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        
        // Mostrar toast
        const toastElement = document.getElementById(toastId);
        if (typeof bootstrap !== 'undefined') {
            const toast = new bootstrap.Toast(toastElement);
            toast.show();
        }
        
        // Remover toast após 5 segundos
        setTimeout(() => {
            if (toastElement) {
                toastElement.remove();
            }
        }, 5000);
    },
    
    // Criar container de toasts
    createToastContainer: function() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '1055';
        document.body.appendChild(container);
        return container;
    },
    
    // Obter ícone do toast
    getToastIcon: function(type) {
        const icons = {
            'success': 'check-circle',
            'danger': 'exclamation-triangle',
            'warning': 'exclamation-triangle',
            'info': 'info-circle'
        };
        return icons[type] || 'info-circle';
    }
};

// Inicializar aplicação quando o DOM estiver carregado
document.addEventListener('DOMContentLoaded', function() {
    DataJudApp.init();
});

// Utilitários globais
window.DataJudApp = DataJudApp;





