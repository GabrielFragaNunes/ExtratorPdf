# Extrator de dados de PDF

Aplicação em Streamlit para importar um ou mais PDFs com dados de empresas, extrair os campos de competência/CNPJ e gerar uma planilha única em CSV com visualização em tabela.

## Arquivo de exemplo
O projeto inclui o arquivo Rubrica_88081039000121_14052024_110404.PDF na raiz do projeto. Ele pode ser usado para validar a extração antes de processar outros PDFs.

## Campos extraídos
- COMP (Competência: MM/AAAA)
- INSCRIÇÃO (CNPJ)
- FPAS (valor inteiro)
- OUTRAS ENT (valor inteiro)
- EMPRESA Empregados/Avulsos (valor decimal)
- RAT (valor decimal)
- OUTRAS ENTIDADES (valor decimal)

## Cálculos detalhados

### Calculo_A
Divide o valor de "Empresa Empregados/Avulsos" por 20%.

**Fórmula:** Empresa_Empregados ÷ 0,20 (equivalente a × 5)

**Exemplo com dados do arquivo de teste:**
- Empresa_Empregados: 11.531,91
- Calculo_A: 11.531,91 ÷ 0,20 = **57.659,55**

### Calculo_B_percentual
Calcula o percentual dividindo o valor de RAT pelo resultado do Calculo_A e multiplicando por 100.

**Fórmula:** (RAT ÷ Calculo_A) × 100

**Exemplo com dados do arquivo de teste:**
- RAT: 4.006,91
- Calculo_A: 57.659,55
- Calculo_B_percentual: (4.006,91 ÷ 57.659,55) × 100 = **6,95%**

### Calculo_C_percentual
Calcula o percentual dividindo o valor de Outras_Entidades pelo resultado do Calculo_A e multiplicando por 100.

**Fórmula:** (Outras_Entidades ÷ Calculo_A) × 100

**Exemplo com dados do arquivo de teste:**
- Outras_Entidades: 6.447,90
- Calculo_A: 57.659,55
- Calculo_C_percentual: (6.447,90 ÷ 57.659,55) × 100 = **11,18%**

## Como executar
1. Instale as dependências com `pip install -r requirements.txt`
2. Execute o app com `streamlit run app.py`
3. Faça upload de um ou mais arquivos PDF ou clique em "Usar PDF de exemplo"
4. Visualize a tabela com os dados extraídos
5. Revise os cálculos (todos extraídos automaticamente do PDF)
6. Baixe o CSV consolidado com todos os registros

Se você quiser um passo a passo de instalação em outra máquina, veja [INSTALACAO.md](INSTALACAO.md).
Se você quiser gerar o pacote ZIP ou o executável portátil, veja [DISTRIBUICAO.md](DISTRIBUICAO.md).

## Uso em outra máquina
Para levar o projeto para outro computador Windows, copie a pasta inteira do projeto e execute o arquivo `setup_and_run.bat`.

O script vai:
1. Criar um ambiente virtual local em `.venv`, se ele ainda não existir
2. Instalar as dependências do `requirements.txt`
3. Abrir a aplicação com Streamlit

Se quiser apenas iniciar depois de já estar tudo instalado, use `run_app.bat`.

## Múltiplos PDFs
Se você fizer upload de vários PDFs, o sistema vai:
1. Extrair os registros de cada arquivo
2. Consolidar tudo em uma única tabela
3. Renumerar a coluna "D" sequencialmente
4. Gerar um único arquivo CSV com todos os dados
