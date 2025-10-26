# Teste de Extração de Participantes - DataJud

Este teste foi criado para extrair informações de **participantes** dos processos do DataJud, com foco especial em **EXEQUENTES** (credores em processos de precatórios).

## Estrutura de Dados

O teste utiliza a seguinte estrutura de dados fornecida:

### Campos Principais do Processo
- `id`: Identificador da origem do processo (Chave)
- `tribunal`: Identificação do Tribunal pela sigla
- `numeroProcesso`: Numeração Única (CNJ) do processo
- `dataAjuizamento`: Data de ajuizamento
- `grau`: Identificação do instância/grau
- `nivelSigilo`: Nível de sigilo
- `formato`: Identificação de processo Físico ou Eletrônico
- `sistema`: Sistema processual de origem
- `classe`: Classe Processual conforme TPU
- `assuntos`: Assuntos do Processo conforme TPU
- `orgaoJulgador`: Órgão Julgador
- `movimentos`: Movimentos Processuais

### Participantes (Foco Principal)

Os **participantes** são extraídos principalmente de:

1. **Movimentos Processuais** (`movimentos`)
   - `complementosTabelados`: Lista de complementos tabelados
     - `codigo`: Código da variável
     - `descricao`: Descrição da variável
     - `nome`: Descrição do complemento
     - `valor`: Código do complemento

2. **Campos de Partes Processuais**
   - Partes do processo (autor, réu, etc)
   - Advogados
   - Representantes

## Funcionalidades do Teste

### Extração de EXEQUENTES

O teste identifica e extrai **EXEQUENTES** (credores) através de:

1. **Análise de Movimentos**
   - Busca em `movimentos.complementosTabelados`
   - Identifica palavras-chave: "exequente", "credor", "beneficiário"
   - Extrai CPF/CNPJ
   - Extrai nome do credor

2. **Análise de Texto**
   - Padrões regex para extrair nomes
   - Padrões para CPF/CNPJ
   - Identificação de tipo de pessoa (Física/Jurídica)

3. **Campos de Partes**
   - Busca em campos de partes processuais
   - Extrai informações de requerentes, requeridos, etc

### Dados Extraídos

Para cada participante encontrado, o teste extrai:

```json
{
  "tipo": "EXEQUENTE",
  "dados": {
    "nome": "Nome do Credor",
    "cpf": "000.000.000-00",
    "tipo_pessoa": "Física",
    "descricao": "Descrição adicional"
  },
  "movimento": "Nome do movimento",
  "data_movimento": "2024-01-01",
  "complemento": {
    "codigo": "123",
    "descricao": "Descrição",
    "nome": "Nome"
  }
}
```

## Como Usar

### Execução Básica

```bash
python test_participantes.py
```

### Executar com Processo Específico

Edite o arquivo `test_participantes.py` e modifique os parâmetros:

```python
test.run_comprehensive_test(
    process_number='10039215520184013200',  # Número do processo (CNJ)
    trf='trf1'  # TRF a ser consultado
)
```

### Via API Web

O teste também está disponível via API web:

```bash
# Inicie o servidor
python web_app.py

# Acesse o endpoint
curl "http://localhost:5000/api/test-exequentes?process_number=10039215520184013200&trf=trf1"
```

## Resultados

O teste gera:

1. **Log Console**
   - Dados do processo
   - Lista de participantes encontrados
   - Agrupamento por tipo (EXEQUENTE, PARTE, etc)

2. **Arquivo JSON**
   - Salvo como `test_result_YYYYMMDD_HHMMSS.json`
   - Contém dados estruturados
   - Inclui informações de debug

## Exemplo de Saída

```
================================================================================
TESTE COMPLETO DE EXTRAÇÃO DE PARTICIPANTES
================================================================================
Processo: 10039215520184013200
TRF: trf1
Analisando 150 movimentos para EXEQUENTES
EXEQUENTES encontrados: 3

================================================================================
RESULTADOS DO TESTE
================================================================================

DADOS DO PROCESSO:
  ID: TRF1_CIVEL_G1_VARA_10039215520184013200
  Número: 10039215520184013200
  Tribunal: TRF1
  Classe: Execução por Precatório
  Assuntos: 2
  Movimentos: 150

PARTICIPANTES ENCONTRADOS:
  Total: 5

EXEQUENTE (3):
  1. JOÃO SILVA - 123.456.789-00
  2. MARIA SANTOS - 987.654.321-00
  3. EMPRESA XYZ LTDA - 12.345.678/0001-90

PARTE (2):
  1. UNIÃO FEDERAL - 00.000.000/0001-91
  2. JUÍZO FEDERAL - N/A

Resultado salvo em: test_result_20240101_120000.json
```

## Configuração

### Variáveis de Ambiente

Certifique-se de configurar:

```bash
DATAJUD_API_KEY=sua_chave_api
DATAJUD_API_URL=url_base_da_api
```

### Dependências

```bash
pip install -r requirements.txt
```

## Estrutura do Projeto

```
datajud/
├── test_participantes.py       # Script de teste principal
├── src/
│   ├── search_engine_final.py  # Motor de pesquisa
│   ├── search_client_final.py  # Cliente de pesquisa
│   └── datajud_client.py       # Cliente base
└── README_TEST_PARTICIPANTES.md # Este arquivo
```

## Troubleshooting

### Erro: "Processo não encontrado"
- Verifique o número do processo (CNJ sem formatação)
- Verifique se o TRF está correto
- Verifique conectividade com a API

### Erro: "Nenhum participante encontrado"
- O processo pode não ter informações de participantes
- Verifique os logs para mais detalhes
- Tente com outro processo

### Erro de importação
```bash
# Certifique-se de estar na pasta raiz do projeto
cd /caminho/para/datajud

# Execute o teste
python test_participantes.py
```

## Desenvolvimento

### Adicionar Novos Tipos de Participantes

Edite o arquivo `test_participantes.py`:

```python
def _get_participant_type(self, data: dict) -> str:
    """Determina o tipo de participante"""
    # Adicione novos tipos aqui
    if 'novo_tipo' in str(data).lower():
        return 'NOVO_TIPO'
    # ...
```

### Modificar Padrões de Extração

Ajuste os regex em `_parse_exequente()`:

```python
name_patterns = [
    r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s]{10,60}?)(?:[-–]|CPF|CNPJ|$)',
    # Adicione novos padrões aqui
]
```

## Licença

Este projeto é parte do DataJud API Client.

## Suporte

Para questões ou problemas, verifique:
1. Logs do sistema
2. Arquivo JSON de resultado
3. Documentação da API DataJud


