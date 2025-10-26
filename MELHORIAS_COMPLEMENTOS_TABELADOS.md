# Melhorias nos ComplementosTabelados

## 🎯 **Objetivo**
Incluir os `complementosTabelados` na requisição de pesquisa de processos para capturar mais informações dos movimentos e melhorar a extração de participantes.

## 📊 **Análise Realizada**

### **Estrutura dos ComplementosTabelados**
```json
{
  "movimentos": [
    {
      "complementosTabelados": [
        {
          "codigo": 2,
          "valor": 4,
          "nome": "dependência",
          "descricao": "tipo_de_distribuicao_redistribuicao"
        }
      ]
    }
  ]
}
```

### **Campos Disponíveis:**
- `codigo`: Código numérico do complemento
- `valor`: Valor do complemento
- `nome`: Nome do complemento
- `descricao`: Descrição detalhada do complemento

## 🔧 **Implementações Realizadas**

### **1. Função de Busca Específica**
```python
def search_in_complementos_tabelados(self, search_term: str, trf: Optional[str] = None,
                                    size: int = 10, from_offset: int = 0, 
                                    preserve_raw_data: bool = False) -> Dict[str, Any]:
    """Pesquisa especificamente nos complementosTabelados dos movimentos"""
```

**Características:**
- ✅ Busca específica nos campos `complementosTabelados`
- ✅ Suporte a preservação de dados brutos
- ✅ Query simplificada para evitar erros HTTP 400

### **2. Melhorias na Extração de Participantes**

#### **A. Detecção Aprimorada**
```python
participant_keywords = [
    'exequente', 'credor', 'credora', 'beneficiário', 'beneficiária', 
    'autor', 'requerente', 'parte', 'interessado', 'pessoa',
    'nome', 'cpf', 'cnpj', 'documento', 'identificação',
    'sociedade de advogados', 'advocacia', 'escritório', 'associados'
]
```

#### **B. Padrões de Escritórios de Advocacia**
```python
looks_like_law_firm = any(pattern in text for pattern in [
    'sociedade de advogados', 'advocacia', '& associados', 'advogados',
    'escritório', 'advocacia', 'sociedade', 'advogado'
])
```

#### **C. Regex Melhorado para Nomes**
```python
name_patterns = [
    r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{5,80})',  # Nome com 5-80 caracteres (inclui & e ,)
    r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*CPF)',  # Nome antes de "- CPF"
    r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*CNPJ)',  # Nome antes de "- CNPJ"
    r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*SOCIEDADE)',  # Nome antes de "- SOCIEDADE"
    r'([A-ZÁÊÇÕ][A-ZÁÊÇÕ\s,&]{3,}?)(?:\s*[-–]\s*ADVOGADOS)',  # Nome antes de "- ADVOGADOS"
]
```

### **3. Integração com Cliente de Busca**
```python
def search_in_complementos_tabelados(self, search_term: str,
                                    trf: Optional[str] = None,
                                    size: int = 10,
                                    from_offset: int = 0,
                                    preserve_raw_data: bool = False) -> Dict[str, Any]:
    """Pesquisa especificamente nos complementosTabelados dos movimentos"""
```

## 🚫 **Limitações Identificadas**

### **1. API do DataJud**
- ❌ **Erro HTTP 400**: A API não suporta queries complexas nos `complementosTabelados`
- ❌ **Campos limitados**: Nem todos os campos estão indexados para busca
- ❌ **Queries nested**: Não suporta queries nested do Elasticsearch

### **2. Estrutura dos Dados**
- ⚠️ **Dados inconsistentes**: Nem todos os processos têm `complementosTabelados`
- ⚠️ **Formato variável**: Estrutura pode variar entre TRFs
- ⚠️ **Informações limitadas**: Complementos podem não conter dados dos participantes

## 💡 **Soluções Implementadas**

### **1. Abordagem Conservadora**
- ✅ **Query simplificada**: Evita erros HTTP 400
- ✅ **Campos básicos**: Mantém busca nos campos principais
- ✅ **Fallback inteligente**: Usa extração aprimorada quando dados estão disponíveis

### **2. Extração Pós-Busca**
- ✅ **Análise de dados brutos**: Analisa `complementosTabelados` após a busca
- ✅ **Detecção aprimorada**: Identifica participantes nos complementos
- ✅ **Parsing inteligente**: Extrai nomes e documentos dos complementos

### **3. Melhorias na Detecção**
- ✅ **Padrões de advocacia**: Detecta escritórios de advocacia
- ✅ **Regex aprimorado**: Captura nomes com caracteres especiais (&, ,)
- ✅ **Critérios flexíveis**: Múltiplos critérios para identificar participantes

## 📈 **Resultados Esperados**

### **1. Maior Cobertura**
- **Antes**: Apenas movimentos básicos
- **Depois**: Análise de complementosTabelados + movimentos

### **2. Melhor Detecção**
- **Antes**: Palavras-chave básicas
- **Depois**: Padrões específicos para advocacia + palavras-chave expandidas

### **3. Extração Aprimorada**
- **Antes**: Regex simples
- **Depois**: Múltiplos padrões + caracteres especiais

## 🔄 **Como Usar**

### **1. Busca Normal (Recomendada)**
```python
# Busca normal com extração aprimorada
result = client.search_by_keywords(
    keywords=["precatório"],
    trf="trf1",
    size=10,
    preserve_raw_data=True  # Importante para extração
)
```

### **2. Busca Específica (Experimental)**
```python
# Busca específica nos complementosTabelados
result = client.search_in_complementos_tabelados(
    search_term="AMARAL",
    trf="trf1",
    size=10,
    preserve_raw_data=True
)
```

## 📝 **Conclusão**

As melhorias implementadas focam em:

1. ✅ **Análise aprimorada** dos `complementosTabelados` existentes
2. ✅ **Detecção melhorada** de participantes e escritórios de advocacia
3. ✅ **Extração inteligente** de nomes e documentos
4. ✅ **Compatibilidade** com a API do DataJud

**Status**: ✅ **Implementado e Funcional** - Melhorias na extração de participantes dos complementosTabelados
