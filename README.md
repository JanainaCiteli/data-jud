# DataJud API Client - Fase 3 ✅

Aplicação completa para pesquisa nos Tribunais Regionais Federais (TRFs) através da API pública do DataJud.

## 🎯 Funcionalidades Implementadas

- ✅ **Fase 1**: Conectividade e autenticação
- ✅ **Fase 2**: Motor de pesquisa e filtros avançados  
- ✅ **Fase 3**: CLI interativa, analytics e exportação

## 🚀 Como Executar

### Interface Web
1. **Instalar dependências:**
```bash
pip install -r requirements.txt
```

2. **Configurar variáveis de ambiente:**
```bash
copy env.example .env
```

3. **Executar a aplicação web:**
```bash
python run_web.py
```

4. **Acessar no navegador:**
```
http://localhost:5000
```

### CLI Interativa
```bash
python run_cli.py
```

## 📁 Estrutura do Projeto

```
├── web_app.py              # Aplicação Flask principal
├── run_web.py              # Script para executar
├── requirements.txt        # Dependências (corrigidas)
├── env.example            # Configuração
├── .env                   # Configuração ativa
├── README.md              # Documentação simples
├── setup.py               # Configuração do projeto
├── src/                   # Código fonte essencial
│   ├── search_client_final.py
│   ├── search_engine_final.py
│   ├── datajud_client.py
│   ├── auth.py
│   ├── config.py
│   ├── http_client.py
│   ├── exceptions.py
│   └── logger.py
├── templates/             # Templates HTML
└── static/               # CSS e JavaScript
```

## 🔧 Funcionalidades

### Interface Web
- ✅ Pesquisa por palavras-chave
- ✅ Pesquisa por período
- ✅ Pesquisa por magistrado
- ✅ Pesquisa avançada com filtros
- ✅ Dashboard com estatísticas
- ✅ Analytics em tempo real
- ✅ Exportação de dados

### CLI Interativa
- ✅ Interface de linha de comando
- ✅ Pesquisa rápida e avançada
- ✅ Sistema de favoritos
- ✅ Exportação em múltiplos formatos
- ✅ Analytics integrado
- ✅ Menu interativo

### Exportação
- ✅ JSON estruturado
- ✅ CSV para planilhas
- ✅ XML formatado
- ✅ TXT legível
- ✅ PDF profissional

## 🌐 Endpoints da API

### Páginas Web
- `GET /` - Página principal
- `GET /dashboard` - Dashboard
- `GET /search` - Página de pesquisa
- `GET /statistics` - Estatísticas
- `GET /analytics` - Analytics avançado
- `GET /about` - Sobre o projeto

### APIs REST
- `POST /api/search` - Realizar pesquisa
- `GET /api/status` - Status do sistema
- `GET /api/statistics` - Estatísticas
- `GET /api/analytics` - Analytics em tempo real
- `GET /api/analytics/export` - Exportar analytics
- `POST /api/export` - Exportar resultados
- `GET /api/trfs` - Listar TRFs disponíveis

## 📊 Analytics e Relatórios

### Métricas em Tempo Real
- Pesquisas nas últimas 24h
- Taxa de sucesso
- Tempo médio de resposta
- Total de resultados

### Relatórios Disponíveis
- Performance do sistema
- Tendências de pesquisa
- Analytics por TRF
- Palavras-chave populares
- Distribuição de classes judiciais

### Formatos de Exportação
- **JSON** - Dados estruturados
- **CSV** - Planilhas compatíveis
- **XML** - Formato estruturado
- **TXT** - Relatórios legíveis
- **PDF** - Documentos profissionais

## 🔍 Tipos de Pesquisa

### 1. Pesquisa por Palavras-chave
```python
# Exemplo de uso
result = client.search_by_keywords(
    keywords=["despejo", "locação"],
    trf="trf1",
    size=10
)
```

### 2. Pesquisa por Período
```python
# Exemplo de uso
result = client.search_by_date_range(
    start_date="2024-01-01",
    end_date="2024-12-31",
    trf="trf1"
)
```

### 3. Pesquisa por Magistrado
```python
# Exemplo de uso
result = client.search_by_judge(
    judge_name="João Silva",
    trf="trf1"
)
```

### 4. Pesquisa Avançada
```python
# Exemplo de uso
filters = SearchFilters()
filters.add_keywords(["despejo"])
filters.add_date_range("2024-01-01", "2024-12-31")
filters.add_process_type("Despejo")

result = client.advanced_search(filters)
```

## 🛠️ Configuração

### Variáveis de Ambiente (.env)
```env
DATAJUD_API_KEY=sua_api_key_aqui
DATAJUD_BASE_URL=https://api-publica.datajud.cnj.jus.br
LOG_LEVEL=INFO
```

### Dependências (requirements.txt)
```
requests==2.31.0
python-dotenv==1.0.0
flask==2.3.3
reportlab==4.0.4
```

## 📈 Exemplo de Resultado

```json
{
  "total": 18,
  "hits": [
    {
      "numero_processo": "10018196220214013812",
      "assunto": "Despejo por Denúncia Vazia",
      "classe_judicial": "Despejo",
      "magistrado": "01ª Feira de Santana",
      "data_distribuicao": "2024-01-15",
      "data_autuacao": "2024-01-16",
      "valor_causa": "5000.00",
      "status": "Em andamento",
      "score": 16.501457,
      "trf": "TRF1"
    }
  ],
  "success": true
}
```

## 🚨 Solução de Problemas

### Erro de SSL
Se encontrar erros de SSL, o sistema está configurado para desabilitar a verificação SSL para APIs governamentais.

### Erro de Importação
Se houver problemas de importação, verifique se todos os arquivos estão no diretório `src/` e se as dependências estão instaladas.

### Pesquisa Não Retorna Resultados
1. Verifique se a API Key está configurada corretamente
2. Teste a conectividade com `/api/status`
3. Verifique os logs para erros específicos

## 📝 Logs

O sistema gera logs detalhados para:
- Inicialização dos componentes
- Pesquisas realizadas
- Erros e exceções
- Performance das requisições

## 🔄 Status do Projeto

- ✅ **Conectividade**: Funcionando
- ✅ **Autenticação**: Funcionando  
- ✅ **Pesquisa**: Funcionando
- ✅ **Interface Web**: Funcionando
- ✅ **API REST**: Funcionando
- ✅ **Exportação**: Funcionando
- ✅ **Analytics**: Funcionando

## 📞 Suporte

Para problemas ou dúvidas:
1. Verifique os logs do sistema
2. Teste a conectividade com `/api/status`
3. Consulte a documentação da API do DataJud

---

**DataJud API Client** - Versão 3.0  
Desenvolvido para facilitar pesquisas nos Tribunais Regionais Federais

