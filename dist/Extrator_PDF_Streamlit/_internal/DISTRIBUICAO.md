# Distribuição

Este projeto tem dois formatos de entrega.

## Opção 1: ZIP com instalação local

Esse formato mantém a estrutura do projeto e instala as dependências na máquina de destino.

Arquivos principais:

1. `setup_and_run.bat`
2. `run_app.bat`
3. `requirements.txt`

Fluxo:

1. Copie o ZIP para a outra máquina.
2. Extraia a pasta.
3. Execute `setup_and_run.bat`.
4. O script cria `.venv`, instala os pacotes e abre o Streamlit.

Use essa opção quando a máquina tiver Python instalado e puder acessar a internet na primeira execução.

## Opção 2: Pacote portátil sem Python instalado

Esse formato gera um executável com dependências embutidas.

Arquivo principal:

1. `build_portable_exe.ps1`

Fluxo:

1. Execute `build_portable_exe.ps1` na máquina de build.
2. Ele gera `release\Extrator_PDF_Streamlit_Portavel.zip`.
3. Copie o ZIP para a máquina de destino.
4. Extraia a pasta e execute `Extrator_PDF_Streamlit.exe`.

Essa opção não exige Python instalado na máquina final.

## Conteúdo do pacote portátil

O pacote gerado inclui:

1. `Extrator_PDF_Streamlit.exe`
2. `app.py`
3. `src/`
4. `README.md`
5. `INSTALACAO.md`
6. `DISTRIBUICAO.md`
7. O PDF de exemplo, se estiver presente

## Observação

O executável portátil precisa ser gerado em uma máquina Windows de build com acesso à internet para instalar o PyInstaller na etapa de empacotamento.