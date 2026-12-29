# 📄 Nogen PDF Reader
![Static Badge](https://img.shields.io/badge/Python-000080)
![Static Badge](https://img.shields.io/badge/PySide6-00FF7F)
![Static Badge](https://img.shields.io/badge/PyMuPDF-00FF7F)
![Static Badge](https://img.shields.io/badge/Open_Source-363636)

Um leitor de PDF simples desenvolvido em Python utilizando interface gráfica com PySide6 e renderização de páginas com PyMuPDF.

## 🚀 Sobre o projeto

O **Nogen PDF Reader** é um aplicativo desktop que permite abrir e visualizar arquivos PDF de forma prática, com navegação entre páginas e suporte a zoom.

O projeto surgiu como uma iniciativa de aprendizado e evoluiu para um leitor de PDF de código aberto, desenvolvido em Python, com foco em simplicidade, desempenho e evolução contínua.

## Demonstração

![Relatório](screenshots/graficos.png)
Demonstração em vídeo (download): https://github.com/danilopctav19/nogen-pdf-reader/raw/refs/heads/main/exemplos/demonstracao.webm

## 🧰 Tecnologias utilizadas

- Python
- PySide6 (interface gráfica)
- PyMuPDF (fitz) para leitura e renderização de PDFs

## ✨ Funcionalidades

- 📂 Abertura de arquivos PDF
- 📑 Histórico de arquivos recentes (até 10 arquivos)
- 📄 Navegação entre páginas
- 🔢 Campo para navegação direta por número da página
- 🔍 Pesquisa em documentos com destaque visual e navegação entre ocorrências
- 🖼️ Painel lateral redimensionável de miniaturas de páginas sincronizado com a leitura
- 🔍 Zoom por botões (+ e -)
- ⌨️ Zoom por porcentagem editável
- 🖱️ Zoom com `Ctrl + roda do mouse`
- ↔️ Fit Width (ajuste à largura da janela)
- 🖼️ Fit Page (ajuste da página inteira à janela)
- 💾 Memorização automática do último documento aberto
- 📍 Restauração da última página visualizada
- 🔄 Restauração do último nível de zoom

## 🚧 Roadmap

### Concluído

- ✅ Navegação entre páginas
- ✅ Zoom
- ✅ Campo de zoom editável
- ✅ Memória da última leitura
- ✅ Fit Width
- ✅ Fit Page
- ✅ Manual do usuário
- ✅ Histórico de arquivos recentes
- ✅ Pesquisa em documentos
- ✅ Miniaturas de páginas

### Próximos avanços (ordem definida: 1, 4, 2, 3)

1. **Estabilidade:** consolidação da abertura consecutiva de PDFs, limpeza de estados entre documentos, correções de ajuste e validação do histórico de recentes.
2. **Distribuição:** preparação de instalação prática no Linux (incluindo **antiX**) e evolução do empacotamento para **Windows**.
3. **Avanços na pesquisa:** melhorias na experiência de busca (como contador de ocorrências e aviso quando não houver resultados).
4. **Avanços nas miniaturas e visualização:** refinamentos no painel lateral e botão alternador **sol/lua (☀️ / 🌙)** para leitura confortável sem quebrar o tema escuro padrão, além de estudar a escolha de tema claro/escuro em fluxo inicial/instalação na fase de distribuição.

## 🎮 Controles

- **Abrir PDF**: botão "Abrir"
- **Miniaturas**: botão "Miniaturas" para exibir ou ocultar o painel lateral (e clique na miniatura para navegar)
- **Próxima página**: botão "→" ou tecla seta direita
- **Página anterior**: botão "←" ou tecla seta esquerda
- **Pesquisar no documento**: `Ctrl+F` (ou campo "Localizar..."), `Enter` / botão "↓" para próxima ocorrência e botão "↑" para anterior
- **Zoom in**: botão "+"
- **Zoom out**: botão "-"
- **Os botões Fit Page e Fit Width são controles diferentes, portanto, podem ser ativados nas caixas de seleção.**

## ▶️ Como executar

1. Instale as dependências:
```bash
pip install -r requirements.txt

Ou pelo modo convencional:

```bash
pip install PySide6 PyMuPDF
```

2. Execute o arquivo principal:
```bash
python main.py
```
### AppImage (Linux):

- Baixe o .AppImage da release v0.4 e dê permissão de execução (chmod +x).

- Em sistemas sem FUSE (como testes em ambientes enxutos, incluindo antiX), rode com --appimage-extract-and-run.

### Windows legacy (7/8/8.1):

- Baixe o .7z (mais leve) ou o .zip (extrai sem baixar outro programa) e execute o EXE, em seguida abra o Boas_vindas.pdf.

- Caso goste a ponto de querer sempre usar o Nogen para abrir PDFs (o que é provável), Abra o Painel de Controle > Programas > Programas Padrão. ⁠
Clique em "Definir programas padrão" ou "Associar um tipo de arquivo ou protocolo a um programa". ⁠
Localize a extensão .pdf, selecione e clique em "Alterar programa…". ⁠
Escolha o NogenPDFReader_x86.exe e confirme com OK.

## 💻 Compatibilidade

| Sistema Operacional | Status |
|---------------------|--------|
| Windows 10/11 | ✅ |
| Windows 7/8/8.1 (Legacy) | ✅ |
| Linux Mint 22.3 | ✅ |
| Debian 13 | ✅ |
| Zorin OS 18 | ✅ |
| Xubuntu 25.10 | ✅ |
| Ubuntu | ✅ |
| antiX | 🧪 |

## 📌 Observações

- Este projeto foi criado com fins educacionais e continua sendo aprimorado como parte do aprendizado em desenvolvimento de software.
- Consumo de memória: em testes com o AppImage da v0.4, o uso de RAM ficou entre 141 MB e 147 MB (acima dos ~49,4 MB observados em teste anterior de .exe no Windows 10 e dos ~44 MB nos Windows 7/8/8.1, devido ao runtime embarcado e às miniaturas).
- Em pacotes portáteis/AppImage, o config.json relativo pode variar conforme o diretório de trabalho; melhorias no caminho de configuração ficam para o próximo ciclo.

## 📄 Documentação

- Manual do usuário
- Relatório de demonstração

## 🌱 Filosofia do projeto

O Nogen PDF Reader busca oferecer uma experiência simples, leve e eficiente para leitura de documentos PDF.

O projeto é desenvolvido como software livre, priorizando código limpo, compatibilidade entre plataformas e evolução contínua.
