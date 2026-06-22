# Instalação

Este projeto roda no Windows como uma aplicação local em Streamlit.

## Requisitos

1. Windows 10 ou Windows 11
2. Python 3.11 ou superior instalado
3. A pasta completa do projeto copiada para a máquina de destino

## Instalação rápida

1. Copie a pasta do projeto para o computador novo.
2. Abra a pasta do projeto no Explorador de Arquivos.
3. Execute o arquivo `setup_and_run.bat`.
4. Aguarde a instalação das dependências.
5. O navegador vai abrir com a aplicação em `http://localhost:8501`.

## Execução depois de instalado

Se a pasta `.venv` já existir, você pode abrir a aplicação com `run_app.bat`.

## Estrutura criada pelo instalador

O script de instalação cria um ambiente virtual local em `.venv` e instala os pacotes definidos em `requirements.txt`.

## Se algo falhar

1. Confirme se o Python está instalado.
2. Confirme se o arquivo `setup_and_run.bat` foi executado dentro da pasta do projeto.
3. Se a instalação não iniciar, tente abrir o terminal na pasta do projeto e executar `py -3 -m venv .venv` manualmente.
4. Depois rode `run_app.bat`.