
# CONTAX RH | Sistema de Gestão de Pessoas

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)

## Sobre o projeto

O CONTAX RH é uma aplicação web Full Stack desenvolvida para centralizar e simplificar processos de gestão de Recursos Humanos.

O projeto surgiu como uma iniciativa pessoal para demonstrar minhas competências em desenvolvimento de software, aplicando conhecimentos de programação na construção de uma solução voltada ao ambiente corporativo.

A aplicação integra frontend, backend e banco de dados, proporcionando uma experiência moderna, intuitiva e responsiva.

## Objetivos

- Centralizar informações de colaboradores.
- Simplificar processos administrativos.
- Facilitar o gerenciamento de férias e documentos.
- Disponibilizar indicadores para acompanhamento gerencial.
- Automatizar a geração de relatórios.
- Aplicar conhecimentos de desenvolvimento Full Stack.

## Funcionalidades

### Dashboard

- Indicadores de funcionários e departamentos.
- Gráficos interativos.
- Acompanhamento de férias.
- Alertas administrativos.
- Histórico de atividades.

### Funcionários

- Cadastro de colaboradores.
- Consulta de informações.
- Edição de registros.
- Exclusão de registros.

### Departamentos

- Cadastro e gerenciamento de departamentos.
- Visualização de colaboradores vinculados.
- Acompanhamento da quantidade de funcionários.

### Férias

- Programação de férias.
- Cálculo automático do período.
- Controle de status.
- Validação de períodos sobrepostos.

### Documentos

- Upload de documentos.
- Visualização de arquivos.
- Download de documentos.
- Exclusão de registros.

### Relatórios

- Exportação de funcionários.
- Exportação de departamentos.
- Exportação de férias.
- Geração de arquivos Excel (.xlsx).

### Autenticação

- Login de usuários.
- Armazenamento de senhas com hash bcrypt.
- Controle de acesso baseado em sessões.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Desenvolvimento backend |
| Flask | Framework web |
| SQLite | Banco de dados |
| HTML5 | Estrutura das interfaces |
| CSS3 | Estilização e responsividade |
| JavaScript | Interatividade |
| Jinja2 | Renderização de templates |
| Chart.js | Gráficos e indicadores |
| Lucide Icons | Ícones da interface |
| OpenPyXL | Exportação de relatórios |
| Flask-Bcrypt | Proteção de senhas |
| Python-dotenv | Variáveis de ambiente |
| Git e GitHub | Controle de versão |

## Arquitetura

A aplicação utiliza uma arquitetura web com renderização de páginas no servidor, integrando o Flask aos templates Jinja2 e ao banco de dados SQLite.

    Usuário
       |
    Frontend
    HTML / CSS / JavaScript
       |
    Backend
    Python / Flask / Jinja2
       |
    Banco de dados
    SQLite

## Estrutura do projeto

    Sistema-RH/
    ├── Site/
    │   ├── static/
    │   │   ├── assets/
    │   │   ├── css/
    │   │   └── js/
    │   ├── templates/
    │   │   └── components/
    │   ├── .env.example
    │   ├── app.py
    │   └── criar_usuario.py
    ├── .gitignore
    ├── requirements.txt
    └── README.md

## Como executar

### 1. Instalar as dependências

    python -m pip install -r requirements.txt

### 2. Acessar a pasta da aplicação

    cd Site

### 3. Configurar o ambiente

Crie um arquivo .env com base no arquivo .env.example.

Gere uma chave secreta utilizando:

    python -c "import secrets; print(secrets.token_hex(32))"

Insira a chave gerada na variável SECRET_KEY do arquivo .env.

### 4. Inicializar o sistema

    python app.py

O banco de dados será inicializado automaticamente.

### 5. Criar um usuário

Em outro terminal, dentro da pasta Site, execute:

    python criar_usuario.py

Informe o e-mail e a senha desejados.

### 6. Acessar a aplicação

    http://127.0.0.1:5000

## Segurança

- Armazenamento de senhas com hash bcrypt.
- Proteção de rotas por autenticação.
- Gerenciamento de sessões.
- Chave secreta armazenada em variável de ambiente.
- Exclusão de arquivos sensíveis do versionamento.
- Consultas SQL parametrizadas nas operações implementadas.

## Status do projeto

Em fase final de desenvolvimento e aprimoramento.

## Autor

**Gabriel das Virgens**

Desenvolvedor Full Stack em formação, com interesse em desenvolvimento de software, automação de processos e soluções tecnológicas para o ambiente corporativo.

[GitHub](https://github.com/gvirgensdev) | [LinkedIn](https://www.linkedin.com/in/gabrieldasvirgens)

## Aviso

Este projeto é uma iniciativa pessoal, independente e demonstrativa, desenvolvida para fins educacionais e de portfólio.

Não se trata de um produto oficial da empresa CONTAX e não possui vínculo comercial ou institucional com ela.

A aplicação não está destinada ao armazenamento de dados reais em produção nesta etapa.
