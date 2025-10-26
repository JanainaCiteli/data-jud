# Busca com Extração de Participantes - Portal DataJud

## Visão Geral

Este recurso adiciona **extração automática de participantes** às pesquisas realizadas no portal DataJud. Quando você busca processos, o sistema agora extrai automaticamente informações sobre **EXEQUENTES** (credores) e outros participantes de cada processo encontrado.

## Como Funciona

1. **Você faz uma busca normal** no portal (por palavras-chave, por data, por magistrado, etc.)
2. **O sistema encontra os processos** que correspondem à sua busca
3. **Para cada processo**, o sistema analisa os movimentos processuais
4. **Extrai os participantes** (principalmente EXEQUENTES em precatórios)
5. **Retorna os resultados** com informações dos participantes

## Novo Endpoint da API

### `/api/search-participants` (POST)

Este endpoint funciona exatamente como o `/api/search`, mas **automaticamente extrai participantes** de cada processo encontrado.

### Parâmetros

```json
{
  "type": "keywords",           // Tipo de busca (keywords, date_range, judge, etc.)
  "query": "precatório",        // Termo de busca
  "trf": "trf1",                // TRF (opcional)
  "size": 10,                   // Número de resultados por página
  "page": 1,                    // Número da página
  "extract_participants": true  // Extrair participantes (padrão: true)
}
```

### Resposta

A resposta inclui tudo que o `/api/search` retorna, **mais**:

```json
{
  "total": 100,
  "hits": [...],
  "participants_summary": {
    "total": 45,
    "by_type": {
      "EXEQUENTE": 30,
      "CREDOR": 10,
      "PARTE": 5
    },
    "unique_names": ["João Silva", "Maria Santos", ...]
  }
}
```

E cada processo na lista inclui:

```json
{
  "numero_processo": "10039215520184013200",
  "participants_count": 3,
  "participants": [
    {
      "tipo": "EXEQUENTE",
      "dados": {
        "nome": "JOÃO SILVA",
        "cpf": "123.456.789-00",
        "tipo_pessoa": "Física"
      }
    }
  ]
}
```

## Como Usar

### 1. Via API Diretamente

```bash
curl -X POST http://localhost:5000/api/search-participants \
  -H "Content-Type: application/json" \
  -d '{
    "type": "keywords",
    "query": "precatório",
    "size": 5,
    "extract_participants": true
  }'
```

### 2. Via Script Python

```python
import requests

response = requests.post('http://localhost:5000/api/search-participants', json={
    'type': 'keywords',
    'query': 'precatório',
    'size': 10
})

result = response.json()
print(f"Encontrados {result['total']} processos")
print(f"Encontrados {result['participants_summary']['total']} participantes")
```

### 3. Via Teste Pronto

```bash
# Inicie o servidor
python web_app.py

# Em outro terminal, execute o teste
python test_search_with_participants.py
```

## Exemplos de Uso

### Buscar Precatórios e Extrair Credores

```python
search_data = {
    "type": "keywords",
    "query": "precatório",
    "size": 20
}

response = requests.post('http://localhost:5000/api/search-participants', 
                        json=search_data)
result = response.json()

# Lista todos os credores encontrados
for process in result['processes']:
    for participant in process.get('participants', []):
        if participant['tipo'] == 'EXEQUENTE':
            nome = participant['dados']['nome']
            cpf = participant['dados']['cpf']
            print(f"{nome} - {cpf}")
```

### Buscar por Magistrado e Ver Participantes

```python
search_data = {
    "type": "judge",
    "query": "Nome do Juiz",
    "size": 15
}

response = requests.post('http://localhost:5000/api/search-participants', 
                        json=search_data)
result = response.json()

print(f"Processos do juiz: {result['total']}")
print(f"Total de participantes: {result['participants_summary']['total']}")
```

## Diferentes Tipos de Busca

### Por Palavras-chave
```json
{
  "type": "keywords",
  "query": "precatório execução"
}
```

### Por Data
```json
{
  "type": "date_range",
  "start_date": "2020-01-01",
  "end_date": "2024-12-31"
}
```

### Por Magistrado
```json
{
  "type": "judge",
  "query": "Nome do Juiz"
}
```

### Por Tipo de Processo
```json
{
  "type": "process_type",
  "query": "Execução"
}
```

### Busca Avançada
```json
{
  "type": "advanced",
  "start_date": "2023-01-01",
  "end_date": "2023-12-31",
  "process_type": "Precatório",
  "keywords": "exequente"
}
```

## Desempenho

⚠️ **Nota de Desempenho:**
- Extrair participantes de cada processo **adiciona tempo** à pesquisa
- Para buscas com muitos resultados, considere limitar o tamanho (`size`)
- O tempo de resposta aumenta proporcionalmente ao número de processos analisados

**Recomendações:**
- Para buscas exploratórias: `size: 5-10`
- Para análises detalhadas: `size: 20-50`
- Evite `size: > 100` em buscas com extração de participantes

## Dados dos Participantes

### Informações Extraídas

Para cada participante encontrado:

- **Nome completo**
- **CPF/CNPJ**
- **Tipo de pessoa** (Física/Jurídica)
- **Tipo de participação** (EXEQUENTE, CREDOR, PARTE, etc.)
- **Movimento processual** onde foi encontrado
- **Data do movimento**
- **Complemento** com detalhes adicionais

### Tipos de Participantes

O sistema identifica vários tipos:

- **EXEQUENTE**: Credores em precatórios
- **CREDOR**: Credores em execuções
- **REQUERENTE**: Autores da ação
- **REQUERIDO**: Réus
- **PARTE**: Outros participantes genéricos

## Casos de Uso

### 1. Análise de Precatórios

Buscar todos os precatórios e listar todos os exequentes:

```python
# Busca precatórios
search_data = {"type": "process_type", "query": "Precatório"}

# Analisa participantes
result = requests.post('/api/search-participants', json=search_data).json()

exequentes = []
for process in result['processes']:
    for p in process.get('participants', []):
        if p['tipo'] == 'EXEQUENTE':
            exequentes.append(p['dados'])

print(f"Total de exequentes: {len(exequentes)}")
```

### 2. Relatório de Credores

Gerar lista de todos os credores de processos em um período:

```python
search_data = {
    "type": "date_range",
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "size": 100
}

result = requests.post('/api/search-participants', json=search_data).json()

# Cria relatório
unique_creditors = set()
for process in result['processes']:
    for p in process.get('participants', []):
        nome = p['dados'].get('nome')
        if nome and nome != 'N/A':
            unique_creditors.add(nome)

print(f"Total de credores únicos: {len(unique_creditors)}")
```

## Troubleshooting

### Erro: "Participantes não extraídos"

**Causa**: O processo pode não ter informações de participantes nos movimentos.

**Solução**: Verifique se o processo tem movimentos com complementosTabelados.

### Erro: "Tempo limite de resposta"

**Causa**: Busca com muitos resultados e extração de participantes.

**Solução**: Reduza o parâmetro `size` (ex: de 100 para 20).

### Erro: "API não responde"

**Causa**: Servidor não está rodando.

**Solução**: Execute `python web_app.py` para iniciar o servidor.

## Estrutura de Resposta Completa

```json
{
  "success": true,
  "total": 50,
  "current_page": 1,
  "total_pages": 5,
  "hits": [
    {
      "numero_processo": "...",
      "assunto": "...",
      "participants_count": 2,
      "participants": [...]
    }
  ],
  "participants_summary": {
    "total": 45,
    "by_type": {
      "EXEQUENTE": 30
    },
    "unique_names": [...]
  }
}
```

## Integração com Frontend

Para usar no frontend JavaScript:

```javascript
async function searchWithParticipants(query) {
  const response = await fetch('/api/search-participants', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      type: 'keywords',
      query: query,
      size: 10
    })
  });
  
  const result = await response.json();
  
  // Mostra processos
  console.log(`Encontrados ${result.total} processos`);
  
  // Mostra participantes
  console.log(`Encontrados ${result.participants_summary.total} participantes`);
  
  // Lista exequentes
  const exequentes = [];
  result.processes.forEach(process => {
    process.participants.forEach(p => {
      if (p.tipo === 'EXEQUENTE') {
        exequentes.push(p.dados.nome);
      }
    });
  });
  
  console.log('Exequentes:', exequentes);
  
  return result;
}
```

## Conclusão

A busca com extração de participantes permite:

✅ Buscar processos normalmente  
✅ Extrair automaticamente informações de participantes  
✅ Identificar exequentes em precatórios  
✅ Gerar relatórios de credores  
✅ Analisar participação em processos  

Tudo isso **integrado** às buscas do portal!


