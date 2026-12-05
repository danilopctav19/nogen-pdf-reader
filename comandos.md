# Pós-instalação do Zorin OS (Teste do Nogen PDF Reader)

## 1. Atualizar o sistema

```bash
sudo apt update
sudo apt upgrade -y
```

---

## 2. Instalar o Python e ferramentas

```bash
sudo apt install -y python3 python3-pip python3-venv git
```

---

## 3. Entrar na pasta do projeto

```bash
cd ~/Downloads/nogen-pdf-reader-main
```

*(Altere o caminho caso o projeto esteja em outra pasta.)*

---

## 4. Criar o ambiente virtual

```bash
python3 -m venv venv
```

---

## 5. Ativar o ambiente virtual

```bash
source venv/bin/activate
```

---

## 6. Atualizar o pip

```bash
pip install --upgrade pip
```

---

## 7. Instalar as dependências

```bash
pip install -r requirements.txt
```

---

## 8. Executar o Nogen PDF Reader

```bash
python main.py
```

---

## 9. Ao terminar

Desativar o ambiente virtual:

```bash
deactivate
```

---

## Caso o projeto seja atualizado

Dentro da pasta do projeto:

```bash
git pull
```

Depois:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

## Testes recomendados

* Abrir um PDF.
* Navegar entre páginas.
* Testar o zoom (+ e -).
* Testar Fit Width.
* Testar Fit Page.
* Abrir um segundo PDF.
* Verificar o histórico.
* Fechar e abrir novamente para confirmar se as preferências foram salvas.

