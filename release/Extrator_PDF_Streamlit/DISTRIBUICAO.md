# Distribuição

Este projeto pode ser enviado para outra máquina como um ZIP portátil.

## Conteúdo do pacote

O pacote distribuído deve conter:

1. `app.py`
2. `src/`
3. `requirements.txt`
4. `README.md`
5. `INSTALACAO.md`
6. `setup_and_run.bat`
7. `run_app.bat`
8. O PDF de exemplo, se quiser manter a validação rápida

## Como gerar o ZIP

Execute o script `empacotar_release.ps1` na raiz do projeto.

Ele vai:

1. Criar uma pasta temporária em `release\Extrator_PDF_Streamlit`
2. Copiar apenas os arquivos necessários
3. Gerar o arquivo `release\Extrator_PDF_Streamlit.zip`

## Como instalar em outra máquina

1. Copie o arquivo ZIP para o outro computador.
2. Extraia o conteúdo em uma pasta local.
3. Execute `setup_and_run.bat`.
4. Aguarde a instalação e a abertura do navegador.

## Observação

Se o computador de destino já tiver o ambiente preparado, basta usar `run_app.bat`.