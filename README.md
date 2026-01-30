# 💰 Controle de Fiado — Sistema Web

Sistema web desenvolvido para **controle de vendas no fiado**, voltado para pequenos comércios que precisam organizar clientes, compras, pagamentos e saldos de forma simples, visual e segura.

O projeto foi desenvolvido **do zero**, com foco em **uso real**, **experiência do usuário** e **deploy em produção**.

---

## 🚀 Funcionalidades

- 🔐 Autenticação de usuários (login)
- 👥 Cadastro de clientes
- 🧾 Lançamento de compras no fiado
- 💵 Registro de pagamentos
- 📊 Dashboard com indicadores:
  - total de clientes
  - total vendido
  - total pago
  - saldo em aberto
- 📈 Gráficos interativos (Chart.js)
- 🔍 Pesquisa por cliente e no histórico
- 📜 Histórico detalhado por cliente
- 📄 Exportação do histórico em PDF
- ↩️ Desfazer última ação (exclusão, pagamento ou lançamento)
- 🌙 Modo claro / escuro
- 💾 Backup do banco de dados
- ⚠️ Página 404 personalizada

---

## 🖥️ Tecnologias Utilizadas

### Backend
- Python
- Flask
- Flask-Login
- SQLite

### Frontend
- HTML5
- Bootstrap 5
- JavaScript
- Chart.js

### Outros
- ReportLab (geração de PDF)
- Git & GitHub
- Deploy no Render

---

## 📁 Estrutura do Projeto

```
controle_fiado/
│
├── app.py
├── requirements.txt
├── README.md
│
├── static/
│
└── templates/
    ├── base.html
    ├── login.html
    ├── index.html
    ├── clientes.html
    ├── historico.html
    ├── lancar.html
    └── 404.html
```

---

## ⚙️ Como Rodar o Projeto Localmente (macOS / Linux)

### 1️⃣ Clonar o repositório
```bash
git clone https://github.com/seu-usuario/controle_fiado.git
cd controle_fiado
```

### 2️⃣ Criar e ativar o ambiente virtual
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Instalar as dependências
```bash
pip install -r requirements.txt
```

### 4️⃣ Rodar a aplicação
```bash
python app.py
```

### 5️⃣ Acessar no navegador
```
http://127.0.0.1:5000
```

---

## 🔐 Login Padrão

Ao iniciar o projeto pela primeira vez, um usuário padrão é criado automaticamente:

```
Usuário: admin
Senha: 1234
```

> ⚠️ Recomenda-se alterar essas credenciais em ambientes reais.

---

## 🌐 Deploy em Produção

O projeto está preparado para deploy no **Render**, utilizando:

- Aplicação Flask
- Banco SQLite
- Diretório `/tmp` para compatibilidade com containers
- Plano gratuito (com hibernação automática)

---

## ⚠️ Observações Importantes

- Em ambiente local, os dados **não são perdidos ao parar o servidor**.
- Em produção (Render Free), o armazenamento **não é persistente**.
- Recomenda-se:
  - realizar backups periódicos
  - ou migrar para um banco persistente (PostgreSQL) em ambientes reais.

---

## 📸 Demonstração

Este projeto possui:
- Dashboard financeiro
- Histórico por cliente
- Exportação em PDF
- Modo escuro

> Prints e demonstração podem ser encontrados no post de apresentação do projeto no LinkedIn.

---

## 🎯 Objetivo do Projeto

Este projeto foi desenvolvido com foco em:
- resolver um problema real de pequenos negócios
- consolidar conhecimentos em backend, frontend e deploy
- demonstrar capacidade de entrega de um produto funcional e completo

---

## 👨‍💻 Autor

Desenvolvido por **Sossella**

📎 LinkedIn: https://www.linkedin.com/in/bruno-sossella-86a867285/

Feedbacks e sugestões são muito bem-vindos 🚀
