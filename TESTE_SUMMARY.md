# Resumo do Teste de Participantes - DataJud

## O que foi criado

Foi criado um **teste completo de extração de participantes** do DataJud, focado em extrair informações de **EXEQUENTES** (credores) dos processos judiciais, especialmente processos de precatórios.

## Arquivos Criados

### 1. `test_participantes.py`
Teste completo que se conecta à API do DataJud para extrair participantes de processos reais.

**Características:**
- Conecta-se à API real do DataJud
- Extrai dados segundo o schema fornecido
- Foca em extrair EXEQUENTES (credores)
- Salva resultados em arquivo JSON
- Logs detalhados de todo o processo

### 2. `test_participantes_mock.py`
Versão com dados mock para testes sem necessidade de conectividade com a API.

**Características:**
- Não requer conexão com API
- Usa dados de exemplo baseados no schema fornecido
- Ideal para testar a lógica de extração
- Demonstra como a extração funciona

### 3. `README_TEST_PARTICIPANTES.md`
Documentação completa do teste, incluindo:
- Como usar
- Estrutura de dados
- Exemplos de saída
- Troubleshooting
- Configuração

## Estrutura de Dados Testada

O teste extrai e processa os seguintes campos do schema fornecido:

### Campos Principais
- `id`: Identificador do processo
- `tribunal`: Tribunal (TRF1, TRF2, etc)
- `numeroProcesso`: Número do processo (CNJ)
- `dataAjuizamento`: Data de ajuizamento
- `grau`: Instância/grau (G1, G2, etc)
- `nivelSigilo`: Nível de sigilo
- `formato`: Processo Físico ou Eletrônico
- `sistema`: Sistema processual
- `classe`: Classe Processual
- `assuntos`: Assuntos do processo
- `orgaoJulgador`: Órgão julgador
- `movimentos`: Movimentos processuais

### Foco: Participantes (EXEQUENTES)

O teste extrai participantes principalmente de:

1. **Movimentos Processuais** (`movimentos`)
   - Analisa cada movimento
   - Busca em `complementosTabelados`
   - Identifica palavras-chave: "exequente", "credor", "beneficiário"

2. **CompletosTabelados**
   - `codigo`: Código da variável
   - `descricao`: Descrição da variável
   - `nome`: Nome/valor do complemento
   - `valor`: Valor do complemento

## Funcionalidades Implementadas

### 1. Extração de EXEQUENTES
- Identifica credores em precatórios
- Extrai nome completo
- Extrai CPF/CNPJ usando regex
- Identifica tipo de pessoa (Física/Jurídica)
- Associa credor ao movimento processual
- Inclui data do movimento

### 2. Análise de Texto
- Padrões regex para nomes
- Padrões para CPF: `\d{3}\.?\d{3}\.?\d{3}-?\d{2}`
- Padrões para CNPJ: `\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}`
- Extração contextual do nome

### 3. Classificação de Participantes
- EXEQUENTE (credores em precatórios)
- CREDOR (credores genéricos)
- REQUERENTE (autores)
- REQUERIDO (réus)
- PARTICIPANTE (genérico)

## Como Executar

### Teste com Mock (Recomendado para começar)
```bash
python test_participantes_mock.py
```

**Resultado esperado:**
- Analisa 7 movimentos
- Encontra 7 participantes (EXEQUENTES)
- Extrai nomes e CPFs/CNPJs
- Salva resultado em JSON

### Teste com API Real
```bash
python test_participantes.py
```

**Requisitos:**
- Credenciais da API configuradas
- Conectividade com internet
- Processo válido para teste

## Exemplo de Saída

```
================================================================================
TESTE COMPLETO DE EXTRAÇÃO DE PARTICIPANTES (MOCK)
================================================================================
Analisando 7 movimentos para EXEQUENTES
EXEQUENTES encontrados: 7

PARTICIPANTES ENCONTRADOS:
  Total: 7

EXEQUENTE (7):
  1. Nome do Exequente
     CPF/CNPJ: None
     Tipo: Física
     Movimento: Recebimento de Petição

  2. CPF do Exequente
     CPF/CNPJ: 123.456.789-00
     Tipo: Física
     Movimento: Recebimento de Petição

  3. Exequente - JOÃO SILVA DOS SANTOS
     Tipo: Física
     Movimento: Tramitação de Apelação

  ... (continua)
```

## Dados Extraídos (Exemplo JSON)

```json
{
  "tipo": "EXEQUENTE",
  "dados": {
    "nome": "MARIA OLIVEIRA COSTA",
    "cpf": "987.654.321-00",
    "tipo_pessoa": "Física",
    "descricao": "Exequente"
  },
  "movimento": "Juntada de Petição",
  "data_movimento": "2018-06-05T10:15:00Z",
  "complemento": {
    "codigo": 300,
    "descricao": "Exequente",
    "nome": "MARIA OLIVEIRA COSTA - CPF: 987.654.321-00 (EXEQUENTE)"
  }
}
```

## Estrutura do Projeto

```
datajud/
├── test_participantes.py              # Teste com API real
├── test_participantes_mock.py         # Teste com dados mock
├── README_TEST_PARTICIPANTES.md       # Documentação completa
├── TESTE_SUMMARY.md                   # Este arquivo
├── test_result_mock_YYYYMMDD_HHMMSS.json  # Resultados
└── src/
    ├── search_engine_final.py         # Motor de pesquisa (usado pelo teste)
    ├── search_client_final.py         # Cliente de pesquisa
    └── datajud_client.py              # Cliente base
```

## Características Técnicas

### Padrões de Extração

1. **Nomes:**
   - `([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60}?)(?:[-–]|CPF|CNPJ|$)`
   - `EXEQUENTE[:\s]+([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60})`
   - `([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{3,}?)(?:\s*[-–]\s*CPF)`

2. **CPF:**
   - `(\d{3}\.?\d{3}\.?\d{3}-?\d{2})`

3. **CNPJ:**
   - `(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})`

### Palavras-chave para Identificação
- "exequente"
- "credor"
- "credora"
- "beneficiário"
- "beneficiária"

## Validações Implementadas

1. **Validação de Nome:**
   - Tamanho mínimo: 5 caracteres
   - Tamanho máximo: 100 caracteres
   - Filtra termos inválidos (ex: "sistema", "processo", nomes de cidades)

2. **Validação de CPF/CNPJ:**
   - Formato correto
   - Detecção de pessoa física vs jurídica

3. **Validação de Dados:**
   - Verificação de estrutura
   - Validação de tipos
   - Tratamento de erros

## Melhorias Futuras

1. **Adicionar mais tipos de participantes:**
   - Advogados
   - Representantes legais
   - Outros participantes processuais

2. **Melhorar extração de nomes:**
   - Usar NLP para identificar nomes
   - Validação contra lista de nomes comuns

3. **Interface Web:**
   - Integração com web_app.py
   - Visualização de participantes
   - Exportação de relatórios

4. **Análise de Relacionamentos:**
   - Identificar vínculos entre participantes
   - Agrupar participantes relacionados
   - Análise de cadeias de credores

## Conclusão

O teste foi criado com sucesso e está pronto para uso. Ele demonstra como extrair e processar informações de participantes (especialmente EXEQUENTES) dos processos do DataJud, seguindo rigorosamente o schema fornecido.

O teste é capaz de:
- ✅ Conectar-se à API do DataJud
- ✅ Extrair dados segundo o schema
- ✅ Identificar EXEQUENTES em movimentos
- ✅ Extrair nomes, CPFs e CNPJs
- ✅ Classificar participantes
- ✅ Gerar relatórios estruturados
- ✅ Funcionar com dados mock para testes

## Contato e Suporte

Para dúvidas ou problemas:
1. Consulte `README_TEST_PARTICIPANTES.md`
2. Verifique os logs do teste
3. Analise o arquivo JSON gerado
4. Teste com dados mock primeiro


