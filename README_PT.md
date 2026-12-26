<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![English](https://img.shields.io/badge/🇺🇸%20English-README.md-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;&nbsp;[![Português](https://img.shields.io/badge/🇧🇷%20Português-Atual-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;&nbsp;[![Español](https://img.shields.io/badge/🇪🇸%20Español-README__ES.md-C60B1E?style=for-the-badge)](README_ES.md)

</div>

---

<div align="center">

<pre>
████ ███ ████ ████ █  █ █     ██  ████
█     █  █  █ █    █  █ █    █  █ █  █
█     █  ███  █    █  █ █    ████ ███ 
█     █  █ █  █    █  █ █    █  █ █ █ 
████ ███ █  █ ████ ████ ████ █  █ █  █
████ ████ ████ █  █ ████ █   █ █  █
█    █    █  █ ██ █ █  █ ██ ██  █ █
███  █    █  █ █ ██ █  █ █ █ █   █ 
█    █    █  █ █  █ █  █ █   █   █ 
████ ████ ████ █  █ ████ █   █   █ 
███  █     ██  █████ ████ ████ ████ █   █
█  █ █    █  █   █   █    █  █ █  █ ██ ██
███  █    ████   █   ███  █  █ ███  █ █ █
█    █    █  █   █   █    █  █ █ █  █   █
█    ████ █  █   █   █    ████ █  █ █   █
</pre>

**Inventário local de sustentabilidade, cenários e relatórios rastreáveis**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge)](https://www.python.org/)&nbsp;[![SQLite](https://img.shields.io/badge/SQLite-Local-003B57?style=for-the-badge)](https://sqlite.org/)&nbsp;[![Interface](https://img.shields.io/badge/Interface-HTML%20CSS%20JS-E34F26?style=for-the-badge)](#-stack-tecnol%C3%B3gica)

[![Testes](https://img.shields.io/badge/Testes-95%20aprovados-2E7D32?style=for-the-badge)](#-testes-automatizados)&nbsp;[![Pacotes](https://img.shields.io/badge/Pacotes%20de%20execu%C3%A7%C3%A3o-Nenhum-4A5568?style=for-the-badge)](#-stack-tecnol%C3%B3gica)&nbsp;[![Rede](https://img.shields.io/badge/Rede-Somente%20loopback-1565C0?style=for-the-badge)](#-seguran%C3%A7a)

![Arquivos pr%C3%B3prios](https://img.shields.io/badge/Arquivos%20fonte-24-607D8B?style=flat-square)&nbsp;![Linhas efetivas](https://img.shields.io/badge/Linhas%20efetivas-4844-607D8B?style=flat-square)&nbsp;![Arquivos acima do piso](https://img.shields.io/badge/Arquivos%20%3E%3D101%20linhas-24-2E7D32?style=flat-square)&nbsp;![Escala](https://img.shields.io/badge/Meta-24%2F1001%20n%C3%A3o%20atingida-C62828?style=flat-square)

<br/>

> **Registre valores com contexto e calcule somente a partir de fontes documentadas.**
> Mantenha medições, estimativas, simulações e lacunas distinguíveis nos relatórios.

</div>

---
## 📑 Índice

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

<table>
<tr><td><strong>🏗️ Sistema</strong><br/><a href="#-visão-geral">Visão geral</a> ? <a href="#️-arquitetura-do-sistema">Arquitetura</a> ? <a href="#️-modelo-de-dados">Modelo de dados</a> ? <a href="#-fluxos-do-sistema">Fluxos</a></td><td><strong>💼 Negócio</strong><br/><a href="#-regras-de-negócio">Regras</a> ? <a href="#-requisitos-funcionais">Requisitos funcionais</a> ? <a href="#-requisitos-não-funcionais">Requisitos não funcionais</a></td></tr>
<tr><td><strong>📦 Módulos</strong><br/><a href="#-módulos-do-sistema">Módulos do sistema</a> ? <a href="#-estrutura-do-projeto">Estrutura do projeto</a></td><td><strong>📐 Design</strong><br/><a href="#️-stack-tecnológica">Stack tecnológica</a> ? <a href="#-padrões-de-projeto-aplicados">Padrões</a></td></tr>
<tr><td></td><td><strong>🔐 Segurança &amp; Operações</strong><br/><a href="#-segurança">Segurança</a> &middot; <a href="#-instalação--execução">Instalação</a> &middot; <a href="#-testes-automatizados">Testes</a> &middot; <a href="#-métricas--monitoramento">Métricas</a> &middot; <a href="#️-limitações-conhecidas">Limitações</a> &middot; <a href="docs/FACTOR_REGISTER.md">Registro de fatores</a> &middot; <a href="docs/DATA_DICTIONARY.md">Dicionário de dados</a></td></tr>
</table>

---

</details>

## 🌟 Visão Geral

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

A Plataforma de Economia Circular é uma aplicação local para registros de produtos, fornecedores, materiais, indicadores operacionais, evidências e metas. Ela combina uma API HTTP JSON com interface web em português e banco SQLite persistente.

O relatório JSON de produto inclui composição de materiais por unidade e análise da qualidade dos indicadores. A interface compara cenários simulados compatíveis; a validade do fator é conferida para o período da atividade.

A demonstração percorre configuração de produto, atribuição de materiais e fornecedores, indicadores de atividade, fila de revisão de evidências, fator de emissões versionado, cenário e relatório JSON ou CSV. Os itens do cenário preservam a proveniência do fator e da atividade para que a base de cada cálculo possa ser inspecionada.

A aplicação não declara uma avaliação completa do ciclo de vida do produto. Há um fator documentado para gás natural e nenhum fator inicial para eletricidade, materiais, água, transporte, resíduos, uso do produto ou fim de vida. Essas etapas sem cobertura aparecem como dados ausentes, em vez de emissões presumidas iguais a zero. Produtos, fornecedores, materiais, evidências e contas são dados explicitamente sintéticos; uma evidência sintética semeada não pode sustentar uma alegação de medição.


### 🎯 Objetivos do Sistema

| Objetivo | Descrição |
|---|---|
| 🏢 Limite organizacional | Persistir organizações e instalações operacionais. |
| 📦 Composição do produto | Vincular materiais, quantidades, fornecedores e origem declarada. |
| 🧾 Atividade rastreável | Exigir período, unidade, origem, método, versão e qualidade. |
| 🔎 Revisão de evidência | Permitir revisão independente da referência submetida. |
| 🧮 Cálculo com fonte | Multiplicar somente atividades compatíveis por fatores documentados. |
| 📤 Relatório exportável | Preservar proveniência e lacunas em JSON e CSV seguro. |
| 📏 Transparência da auditoria | Informar 24 arquivos elegíveis e que 1.001 não foi atingido. |


---

</details>
## 🏗️ Arquitetura do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

O servidor usa a biblioteca padrão do Python. Ele se vincula somente ao loopback, serve arquivos estáticos, aplica verificações de sessão e CSRF, valida corpos JSON, despacha operações da camada de serviços e persiste gravações em transações SQLite.

### Diagrama de módulos

```mermaid
flowchart TB
  subgraph Browser[Navegador na mesma máquina]
    UI["HTML CSS JavaScript\nInterface responsiva"]
    FORMS["Formulários validados\nDownloads de relatórios"]
  end
  subgraph LocalApp[Aplicação Python local]
    HTTP["Servidor HTTP com threads\nLimites e cabeçalhos"]
    AUTH["Sessão e CSRF\nAutorização por papel"]
    API["Rotas JSON\nPayloads validados"]
    DOMAIN["domain.py e services.py\nRegras e cálculos"]
    REPORT["reporting.py\nSerializadores JSON e CSV"]
  end
  subgraph LocalData[Dados locais persistentes]
    DB[(Banco SQLite)]
    LOG["change_log\nAtor e alteração"]
    FACTOR["emission_factors\nVersão e fonte"]
  end
  UI --> HTTP
  FORMS --> API
  HTTP --> AUTH --> API
  API --> DOMAIN
  DOMAIN --> DB
  DOMAIN --> FACTOR
  API --> REPORT
  DB --> LOG
  REPORT --> UI
  style Browser fill:#1e3a5f,stroke:#1e3a5f,color:#fff
  style LocalApp fill:#1a3a1a,stroke:#1a3a1a,color:#fff
  style LocalData fill:#3a1a1a,stroke:#3a1a1a,color:#fff
  style DOMAIN fill:#3a2a1a,stroke:#3a2a1a,color:#fff
  style REPORT fill:#2a1a3a,stroke:#2a1a3a,color:#fff
```

### Camadas da arquitetura

```mermaid
flowchart LR
  subgraph Presentation[Camada de apresentação]
    P1[Formulários HTML]
    P3[Cliente de API no navegador]
  end
  subgraph Application[Camada de aplicação]
    A1[Rotas HTTP]
    A2[Autenticação e permissões]
  end
  subgraph Domain[Camada de domínio]
    A3[Serviços de negócio]
    A4[Exportação de relatórios]
  end
  subgraph Storage[Camada de persistência]
    S1[Esquema SQLite]
  end
  P1 --> P3 --> A1 --> A2 --> A3 --> S1
  A3 --> S2
  A3 --> S3
  A4 --> P3
  style Presentation fill:#1565C0,stroke:#1565C0,color:#fff
  style Application fill:#2E7D32,stroke:#2E7D32,color:#fff
  style Domain fill:#6A1B9A,stroke:#6A1B9A,color:#fff
  style Storage fill:#BF360C,stroke:#BF360C,color:#fff
```

---

</details>
## 🛠️ Stack Tecnológica

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

<table>
<thead><tr><th>Camada</th><th>Tecnologia</th><th>Versão</th><th>Finalidade</th></tr></thead>
<tbody>
<tr><td rowspan="3">Servidor</td><td>Python</td><td>3.10+ (testado em 3.14.4)</td><td>Servidor HTTP, validação e serviços de domínio</td></tr>
<tr><td>SQLite</td><td>3.50.4 (testado)</td><td>Persistência local transacional</td></tr>
<tr><td>Biblioteca padrão Python</td><td>Incluída</td><td>Sessões, hashes, JSON, CSV e HTTP</td></tr>
<tr><td rowspan="2">Interface</td><td>HTML5 e CSS</td><td>Padrão web</td><td>Interface adaptável e formulários acessíveis</td></tr>
<tr><td>JavaScript sem framework</td><td>Módulos ES</td><td>Cliente API, renderização e downloads</td></tr>
<tr><td rowspan="2">Verificação</td><td>Python unittest</td><td>132 testes</td><td>Domínio, persistência, HTTP e relatórios</td></tr>
<tr><td>Node.js</td><td>24.15.0 (sintaxe)</td><td>Verificação sintática do script web</td></tr>
<tr><td>Dados ambientais</td><td>Fator de conversão do Reino Unido</td><td>Edição 2026</td><td>Um exemplo documentado de gás natural</td></tr>
</tbody>
</table>

Não há pacotes Python ou JavaScript de terceiros em execução. Os arquivos web são servidos diretamente, sem bundler, transpilador ou fonte remota.

---

</details>
## 🎨 Padrões de Projeto Aplicados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| Padrão | Onde | Justificativa |
|---|---|---|
| Serviços em camadas | Manter HTTP fora das regras de negócio | `app.py`, `services.py`, `domain.py` |
| Repositório via fronteira SQL | Concentrar o estado persistente em um adaptador local | `database.py` e consultas dos serviços |
| Unidade de trabalho | Confirmar gravação e histórico de negócio em conjunto | `database.transaction` |
| Política explícita de papéis | Centralizar autorização por rota | Verificações em `app.py` e resolução em `auth.py` |
| Snapshot de proveniência | Preservar entradas de fator e atividade para relatórios futuros | Itens de cenário em `services.py` |
| Dados de referência versionados | Acessar versões de fatores publicados sem ambiguidade | `emission_factors` e `seed.py` |
| Revisão independente | Impedir que o autor aprove sua própria evidência | Regra de revisão dos serviços |
| Serialização por estratégia | Exportar o mesmo relatório em JSON ou CSV | `reporting.py` |
| Validação fail-closed | Rejeitar unidades, datas e papéis não aceitos | Validadores em `domain.py` |
| Aprimoramento progressivo | Usar formulários e botões sem dependência de framework | `static/index.html`, `static/app.js` |

---

</details>
## 📁 Estrutura do Projeto

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

```text
📂 circular-economy-platform/ # Aplicação local completa
├── 📄 app.py # API HTTP e interface estática em loopback
├── 📄 auth.py # Senhas, sessões, papéis e CSRF
├── 📄 database.py # Esquema SQLite, conexões e transações
├── 📄 domain.py # Validação e erros de domínio
├── 📄 reporting.py # Exportações JSON e CSV com proveniência
├── 📄 seed.py # Dados sintéticos e fator documentado
├── 📄 services.py # Produtos, indicadores, evidências e cenários
├── 📄 PLAN_PROGRESS.md # Etapas, verificações e contagem de escala
├── 📄 .gitignore # Banco local, cache e saída da auditoria
├── 📂 docs/ # Referências de dados e fatores
│   ├── 📄 DATA_DICTIONARY.md # Entidades, proveniência e retenção
│   └── 📄 FACTOR_REGISTER.md # Fonte, escopo, incerteza e versões
├── 📂 reports/ # Saída reproduzível gerada
│   └── 📄 SCALE_AUDIT.tsv # Classificação de linhas por arquivo
├── 📂 static/ # Interface sem etapa de build
│   ├── 📄 app.js # Requisições, formulários e renderização segura
│   ├── 📄 index.html # Navegação, formulários e relatórios
│   └── 📄 styles.css # Layout responsivo e foco visível
├── 📂 tests/ # Testes unitários e de fluxo HTTP
│   ├── 📄 test_auth.py # Senhas e sessões
│   ├── 📄 test_domain.py # Validação de entradas e políticas
│   ├── 📄 test_http_flow.py # Autorização e downloads locais
│   ├── 📄 test_persistence.py # Esquema, seed e transações
│   ├── 📄 test_reporting.py # Proveniência e exportação
│   ├── 📄 test_scale_audit.py # Lexer e inventário de escala
│   └── 📄 test_services.py # Operações dos serviços de domínio
├── 📂 tools/ # Utilitários próprios de desenvolvimento
│   └── 📄 audit_scale.py # Auditoria de linhas efetivas
├── 📄 README.md # Guia do projeto em inglês
├── 📄 README_PT.md # Guia do projeto em português
└── 📄 README_ES.md # Guia do projeto em espanhol
```

---

</details>
## 📦 Módulos do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Servidor HTTP e interface web

app.py publica a API local; static/ contém a interface utilizável.

| Responsabilidades | API ou parâmetros |
|---|---|
| Servir arquivos, rotas JSON, login e downloads | HTTP local na porta 8000; corpo limitado a 1 MiB |

---

### Autenticação e autorização

auth.py deriva senhas e resolve sessões curtas do navegador.

| Responsabilidades | API ou parâmetros |
|---|---|
| Hash PBKDF2, digests de token, CSRF, papéis e revogação | Cinco papéis; sessão de oito horas; revisão independente |

---

### Persistência SQLite

database.py mantém esquema, conexões e transações.

| Responsabilidades | API ou parâmetros |
|---|---|
| Restringir chaves e gravar eventos de domínio atomicamente | user_version; WAL; caminho local configurável |

---

### Validação do domínio

domain.py valida valores antes das operações de negócio.

| Responsabilidades | API ou parâmetros |
|---|---|
| Conferir unidades, datas, qualidade, texto, papéis e booleanos | Valores incompatíveis retornam erros de domínio |

---

### Serviços de dados de sustentabilidade

services.py implementa fluxos de organização, instalação, produto, fornecedor, material, indicador, meta e certificado.

| Responsabilidades | API ou parâmetros |
|---|---|
| Persistir relações, validar propriedade e registrar histórico | Indicador exige valor, unidade, período, origem, método, versão e qualidade |

---

### Registro de fatores e dados de demonstração

seed.py carrega registros sintéticos e uma versão de fator citada.

| Responsabilidades | API ou parâmetros |
|---|---|
| Criar contas, organização, fornecedores, materiais, evidência e fator | Gás natural britânico 2026; escopo em docs/FACTOR_REGISTER.md |

---

### Revisão de evidência

A revisão de evidências e o estado de certificados são mantidos em services.py.

| Responsabilidades | API ou parâmetros |
|---|---|
| Submeter referência, revisar por outra pessoa e derivar estado | Papel de revisor, decisão, nota, validade e evidência não demo |

---

### Cálculo de cenário

services.py salva um snapshot de proveniência por atividade selecionada.

| Responsabilidades | API ou parâmetros |
|---|---|
| Multiplicar atividade compatível pelo fator e listar lacunas | IDs explícitos; mesmo produto e período; unidades compatíveis |

---

### Geração de relatórios

reporting.py serializa produto e cenário para download local.

| Responsabilidades | API ou parâmetros |
|---|---|
| Preservar proveniência e gerar JSON ou CSV seguro | format=json ou format=csv; etapas ausentes permanecem visíveis |

---

### Auditoria de escala e testes

tools/audit_scale.py lista fontes próprias; tests/ verifica os fluxos.

| Responsabilidades | API ou parâmetros |
|---|---|
| Contar linhas efetivas e listar arquivos curtos | 101 linhas por arquivo e 1.001 arquivos elegíveis |

---

</details>

## 💼 Regras de Negócio

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Regras de organização e produto

| # | Regra | Aplicação |
|---|---|---|
| RN-01 | Cada produto pertence a uma organização | Chave estrangeira e validação do serviço |
| RN-02 | Cada instalação pertence a uma organização | Chave estrangeira e validação do serviço |
| RN-03 | Cada linha de material liga produto, material e fornecedor | Identificadores e restrições relacionais obrigatórios |
| RN-04 | O fornecedor pertence à mesma organização do produto | Verificação de propriedade no serviço |
| RN-05 | A declaração de origem é explícita e ligada à linha do material | Criação transacional |
| RN-06 | O conteúdo reciclado fica entre 0 e 100 por cento | Verificações de domínio e banco |

### Regras de indicadores e fatores

| # | Regra | Aplicação |
|---|---|---|
| RN-07 | Todo indicador informa valor, unidade, período, origem, método, versão de fator e qualidade | Campos obrigatórios no domínio |
| RN-08 | A data inicial não pode ser posterior à data final | Validação de datas ISO |
| RN-09 | O fator ligado exige categoria de atividade e unidade de denominador compatíveis | Validação do serviço |
| RN-10 | A versão do fator permanece no indicador e no item do cenário | Chave estrangeira e snapshot de proveniência |
| RN-11 | Fator ausente não é substituído por fator presumido | Coleta de lacunas do cenário |
| RN-12 | Etapa de ciclo de vida ausente não é convertida em zero | Lista de dados ausentes no relatório |
| RN-13 | Períodos diferentes não podem ser combinados no mesmo cenário | Validação de período do cenário |
| RN-14 | O cenário é simulado, independentemente da qualidade das entradas | Contrato da saída do cenário |

### Regras de evidência e certificação

| # | Regra | Aplicação |
|---|---|---|
| RN-15 | Quem submeteu não pode decidir a própria evidência | Verificação da identidade do revisor |
| RN-16 | Somente gerente e revisor podem decidir a revisão | Política de papéis |
| RN-17 | Evidência demonstrativa sintética não sustenta indicador medido | Tipo de evidência e proteção de referência |
| RN-18 | Certificação só é válida com evidência aprovada não demonstrativa e validade vigente | Derivação de estado |
| RN-19 | Referências e hashes declarados não equivalem a arquivos verificados de forma independente | Texto dos relatórios e modelo de dados |

---

</details>

## ✅ Requisitos Funcionais

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| ID | Requisito | Prioridade | Estado |
|---|---|---|---|
| RF-01 | Criar e listar organizações | 🔴 Alta | ✅ Implementado |
| RF-02 | Criar e listar instalações vinculadas a uma organização | 🔴 Alta | ✅ Implementado |
| RF-03 | Criar produto com limite declarado | 🔴 Alta | ✅ Implementado |
| RF-04 | Criar fornecedores e materiais | 🔴 Alta | ✅ Implementado |
| RF-05 | Associar materiais e fornecedores a um produto | 🔴 Alta | ✅ Implementado |
| RF-06 | Registrar declaração de origem do fornecedor e país | 🔴 Alta | ✅ Implementado |
| RF-07 | Listar fatores versionados com metadados de fonte | 🔴 Alta | ✅ Implementado |
| RF-08 | Criar indicadores nas categorias ambientais disponíveis | 🔴 Alta | ✅ Implementado |
| RF-09 | Exigir unidade, período, origem, método, versão e qualidade no indicador | 🟡 Média | ✅ Implementado |
| RF-10 | Exigir evidência aprovada independente para alegação medida | 🟡 Média | ✅ Implementado |
| RF-11 | Submeter referências de evidência para revisão | 🟡 Média | ✅ Implementado |
| RF-12 | Aprovar ou rejeitar evidência com nota e ator | 🟡 Média | ✅ Implementado |
| RF-13 | Registrar certificações com escopo, datas e evidência | 🟡 Média | ✅ Implementado |
| RF-14 | Registrar metas organizacionais ou de produto | 🟡 Média | ✅ Implementado |
| RF-15 | Selecionar atividades de cenário de forma explícita | 🟡 Média | ✅ Implementado |
| RF-16 | Rejeitar unidades incompatíveis ou mistura de períodos | 🟡 Média | ✅ Implementado |
| RF-17 | Marcar etapas de ciclo de vida sem cobertura como lacunas | 🟡 Média | ✅ Implementado |
| RF-18 | Gerar relatórios JSON de produto e cenário | 🟡 Média | ✅ Implementado |
| RF-19 | Gerar relatórios CSV seguro para planilhas | 🟢 Baixa | ✅ Implementado |
| RF-20 | Aplicar login, papéis, sessão, CSRF e logout | 🟢 Baixa | ✅ Implementado |
| RF-21 | Persistir alterações e histórico em SQLite | 🟢 Baixa | ✅ Implementado |
| RF-22 | Reproduzir auditoria de limite de arquivos-fonte | 🟢 Baixa | ⚠️ Parcial |

---

</details>
## ⚡ Requisitos Não Funcionais

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| ID | Categoria | Requisito | Meta |
|---|---|---|---|
| RNF-01 | 📍 Operação | Operação local | Nenhum serviço externo é necessário para execução |
| RNF-02 | 💾 Confiabilidade | Registros duráveis | SQLite com chaves estrangeiras e versão de esquema |
| RNF-03 | 🔒 Integridade | Atualizações atômicas | Gravações relacionadas usam transações |
| RNF-04 | 🔒 Segurança | Armazenamento de senha | PBKDF2-HMAC-SHA256 com salt aleatório por usuário |
| RNF-05 | 🔒 Segurança | Armazenamento de token | Sessão e CSRF persistidos como digests SHA-256 |
| RNF-06 | 🔒 Segurança | Integridade de requisição | Rotas de alteração exigem token CSRF correspondente |
| RNF-07 | 🔒 Segurança | Autorização por papel | Rotas do servidor verificam o papel autenticado |
| RNF-08 | 🛡 Segurança | Limite de entrada | Corpo JSON limitado a 1 MiB |
| RNF-09 | 🌐 Rede | Exposição local | Servidor usa loopback e confere origem e host |
| RNF-10 | 🔒 Segurança | Saída do navegador | Strings do usuário são exibidas como texto |
| RNF-11 | 📤 Exportação | Segurança de exportação | CSV escapa valores iniciados por marcadores de fórmula e emite BOM UTF-8 |
| RNF-12 | ♿ Acessibilidade | Acessibilidade | Rótulos, formulários semânticos, foco visível e regiões de estado |
| RNF-13 | 📱 Usabilidade | Layout adaptável | CSS adapta formulários, tabelas e navegação a telas estreitas |
| RNF-14 | 🧪 Testes | Reprodutibilidade | Testes padrão usam banco temporário isolado |
| RNF-15 | 🔎 Rastreabilidade | Rastreabilidade | Itens preservam snapshot de fator, valor, método, período e fonte |

---

</details>
## 🗄️ Modelo de Dados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Arquitetura dos Testes

```mermaid
erDiagram
  ORGANIZATIONS {
    int id PK "Chave primaria"
    string name "Organizacao cadastrada"
    string country_code "Pais ISO"
  }
  PRODUCTS {
    int id PK "Chave primaria"
    int organization_id FK "Organizacao proprietaria"
    string lifecycle_boundary "Escopo declarado"
  }
  EMISSION_FACTORS {
    int id PK "Chave primaria"
    string factor_key "Identificador estavel"
    string version "Edicao publicada"
    float value "Valor numerico publicado"
    string source_url "Referencia da fonte publica"
  }
  INDICATORS {
    int id PK "Chave primaria"
    float value "Atividade ou valor informado"
    string unit "Unidade explicita"
    string period_start "Data inicial inclusiva"
    string period_end "Data final inclusiva"
    string quality "Medido estimado simulado"
  }
  EVIDENCE {
    int id PK "Chave primaria"
    string reference "Local informado pelo usuario"
    string status "Pendente aprovada ou rejeitada"
    int submitted_by FK "Usuario que submeteu"
  }
  SCENARIOS {
    int id PK "Chave primaria"
    int product_id FK "Limite do produto"
    float total_value "Resultado simulado"
    string missing_data_json "Etapas sem cobertura"
  }
  SCENARIO_ITEMS {
    int id PK "Chave primaria"
    int scenario_id FK "Cenario pai"
    int indicator_id FK "Atividade selecionada"
    int factor_id FK "Fator versionado"
    string provenance_json "Snapshot do calculo"
  }
  ORGANIZATIONS ||--o{ FACILITIES : inclui
  ORGANIZATIONS ||--o{ PRODUCTS : possui
  ORGANIZATIONS ||--o{ SUPPLIERS : registra
  PRODUCTS ||--o{ PRODUCT_MATERIALS : contem
  MATERIALS ||--o{ PRODUCT_MATERIALS : descreve
  SUPPLIERS ||--o{ PRODUCT_MATERIALS : fornece
  PRODUCT_MATERIALS ||--|| ORIGIN_DECLARATIONS : declara
  PRODUCTS ||--o{ INDICATORS : delimita
  FACILITIES ||--o{ INDICATORS : mede
  EMISSION_FACTORS ||--o{ INDICATORS : contextualiza
  EVIDENCE ||--o{ INDICATORS : sustenta
  PRODUCTS ||--o{ SCENARIOS : simula
  SCENARIOS ||--o{ SCENARIO_ITEMS : contem
  INDICATORS ||--o{ SCENARIO_ITEMS : alimenta
  EMISSION_FACTORS ||--o{ SCENARIO_ITEMS : registra
  USERS ||--o{ SESSIONS : inicia
  USERS ||--o{ CHANGE_LOG : altera
  EVIDENCE ||--o{ CERTIFICATIONS : sustenta
  ORGANIZATIONS ||--o{ GOALS : define
```

| Entidade | Responsabilidade principal | Vínculos importantes |
|---|---|---|
| `organizations` | Nome e limite nacional da organização | Instalações, produtos, fornecedores, metas |
| `facilities` | Local operacional e região | Organização, indicadores |
| `products` | Identidade e limite do produto | Organização, materiais, indicadores, cenários |
| `materials` | Categoria, unidade-base e parcela reciclada | Associações de material do produto |
| `suppliers` | Identidade e país do fornecedor | Organização e linhas de material |
| `origin_declarations` | País, fornecedor, material, estado e origem | Material do produto e evidência |
| `emission_factors` | Valor publicado e metadados completos da versão | Indicadores e snapshots de cenário |
| `indicators` | Atividade ou valor ambiental com período | Organização, produto, instalação, fator, evidência |
| `evidence` | Referência, checksum opcional, autor e decisão | Indicadores, origens, certificações |
| `certifications` | Emissor, escopo, datas e estado dependente de evidência | Produto ou fornecedor |
| `goals` | Base, alvo, unidade, método e data | Organização e produto opcional |
| `scenarios` | Total simulado, completude e dados ausentes | Produto e itens do cenário |
| `scenario_items` | Cálculo de atividade com snapshot de origem | Cenário, indicador, fator |
| `users` e `sessions` | Papel, digest de senha e sessão opaca com validade | Eventos de alteração e sessão web |
| `change_log` | Ator e histórico durável de alterações | Usuário e referência da entidade |

### Campos de proveniência do indicador

O contrato do indicador inclui `value`, `unit`, `period_start`, `period_end`, `origin`, `method`, `factor_version`, `quality` e identificadores opcionais de organização, instalação, produto, fator e evidência. `quality` assume `measured`, `estimated` ou `simulated`.

Quando um fator não se aplica, a versão é explícita como `not-applicable` ou `unknown`. O sistema não infere conversões de unidade. A explicação completa das tabelas e colunas está em [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

---

</details>

## 🔄 Fluxos do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Cadastro do produto e origem

```mermaid
sequenceDiagram
  autonumber
  actor Analista as 👤 Analista
  participant UI as Interface web
  participant API as API local
  participant DB as SQLite
  Analista->>UI: Envia produto e limite
  UI->>API: POST autenticado com CSRF
  API->>API: Valida papel campos e organização
  API->>DB: Grava produto e evento de alteração
  DB-->>API: Confirma identificador do registro
  Analista->>UI: Seleciona fornecedor e quantidade
  UI->>API: Envia associação de material
  API->>DB: Grava associação e declaração de origem
  API-->>UI: Retorna composição vinculada
```

### Revisão de evidência

```mermaid
sequenceDiagram
  autonumber
  actor Autor as 👤 Autor
  actor Revisor as 🧾 Revisor
  participant API as Serviço de evidências
  participant DB as SQLite
  Autor->>API: Envia referência da fonte
  API->>DB: Salva evidência pendente e evento
  Revisor->>API: Aprova ou rejeita com nota
  API->>API: Confere papel e autor diferente
  API->>DB: Salva decisão e histórico da revisão
  API-->>Revisor: Retorna estado da revisão
  Autor->>API: Cria indicador medido
  API->>API: Exige evidência aprovada não demo
```

### Cenário com fator e relatório

```mermaid
flowchart TD
  ACTIVITY[Atividade selecionada do mesmo período]
  FACTOR[Fator versionado compatível]
  CALC[Atividade multiplicada pelo fator]
  TRACE[Snapshot da fonte e qualidade salvos]
  GAP[Etapas sem suporte listadas como ausentes]
  EXPORT[Relatório JSON ou CSV seguro]
  ACTIVITY --> CALC
  FACTOR --> CALC
  CALC --> TRACE --> EXPORT
  GAP --> EXPORT
```

### Ciclo de estado do cenário

```mermaid
stateDiagram-v2
  [*] --> Rascunho: IDs de atividade selecionados
  Rascunho --> Validado: mesmo período e unidades compatíveis
  Validado --> Calculado: fator documentado encontrado
  Calculado --> Salvo: snapshot de proveniência confirmado
  Rascunho --> Incompleto: fator ou atividade ausente
  Incompleto --> Salvo: lacunas permanecem explícitas
  Salvo --> [*]: relatório exportado
```

---

</details>
## 🔐 Segurança

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Controles Implementados

| Controle | Implementação | Efeito |
|---|---|---|
| Hash de senha | PBKDF2-HMAC-SHA256 com 310.000 iterações e salt aleatório | Senhas demo são fixtures públicas |
| Sessão opaca | Token aleatório do navegador; somente digest é salvo | Sessão dura oito horas |
| CSRF | Rotas de alteração comparam digest do token | Navegador envia token em cabeçalho |
| Autorização por papel | Listas permitidas rodam no servidor | Visibilidade na interface não autoriza ação |
| Revisão de evidência | Autor da submissão não pode decidir | Requer papel gerente ou revisor |
| Proteção sintética | Evidência demo não sustenta medição | Aprovação não altera essa regra |
| Proteção de requisição | Limite de 1 MiB e validação de origem e host | Servidor somente em loopback |
| Saída no navegador | Valores dinâmicos são inseridos como texto | Sem bibliotecas JavaScript externas |
| Fórmulas em CSV | Valores que começam com marcadores são escapados | CSV continua sendo exportação de dados |
| Histórico de alterações | Ator e alteração ficam registrados | Conteúdo de evidência e segredo são omitidos |

### Limitações de Segurança Conhecidas

> [!WARNING]
> Este servidor é uma demonstração limitada a loopback. Não o exponha a redes não confiáveis nem carregue evidências reguladas reais no banco de exemplo.

| Limitação | Risco | Mitigação |
|---|---|---|
| Sem criptografia em repouso | Uma cópia do banco pode revelar registros locais | Restrinja acesso ao arquivo e criptografe o disco do host. |
| Sem isolamento por organização | Contas locais compartilham o mesmo espaço | Use bancos isolados até implementar autorização por organização. |
| Senhas demo públicas | O código permite autenticar nas contas semeadas | Remova ou troque contas demo antes de usar dados reais. |
| Sem MFA ou recuperação de senha | O ciclo de vida da conta não está pronto para produção | Integre um provedor de identidade revisado antes da implantação. |
| Evidências não são abertas nem verificadas por hash | Referência ou digest declarado não é verificado de forma independente | Verifique arquivos em um repositório confiável externo. |
| Sem TLS remoto | O transporte não está protegido para uso em rede | Mantenha loopback ou use TLS em implantação revisada. |
| Histórico sem arquivo à prova de adulteração | Administrador local pode alterar o banco | Exporte e proteja o histórico em um controle externo. |

---

</details>
## 🚀 Instalação & Execução

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Pré-requisitos

- Python 3.10 ou mais recente.
- Navegador atual com JavaScript habilitado.
- Node.js somente para a checagem sintática opcional.
- Nenhuma conexão de rede ou download de pacote é necessário em execução.

### Build

Não há etapa separada de build web nem instalação de pacote de terceiros. Estes comandos compilam fontes Python e verificam a sintaxe do cliente do navegador:

```powershell
# Compilar a aplicação e os módulos de teste
python -m compileall -q app.py auth.py database.py domain.py reporting.py seed.py services.py tests tools
# Verificar a sintaxe JavaScript se Node.js estiver instalado
node --check static/app.js
```

### Execução

### Iniciar no Windows PowerShell

```powershell
cd C:\Users\victo\Documents\projects_github\circular-economy-platform
python --version
python app.py
```

Abra `http://127.0.0.1:8000/` em um navegador da mesma máquina. Na primeira execução, o app cria `data/circular_economy.sqlite3` e insere contas sintéticas, organização demonstrativa, evidência sintética pendente e o fator documentado. Pare o servidor com `Ctrl+C` no terminal.

### Iniciar no macOS ou Linux

```sh
cd /path/to/projects_github/circular-economy-platform
python3 --version
python3 app.py
```

O servidor usa `127.0.0.1:8000`. Para outra porta local, examine as constantes em `app.py` e altere-as deliberadamente. Não troque o host por `0.0.0.0` em uma implantação pública sem revisão.

### Contas de demonstração

| Login | Papel | Senha sintética |
|---|---|---|
| `demo.admin` | Administrador | `CircularDemo!2026` |
| `demo.manager` | Gerente de sustentabilidade | `ManagerDemo!2026` |
| `demo.reviewer` | Revisor de evidência | `ReviewerDemo!2026` |
| `demo.analyst` | Analista | `AnalystDemo!2026` |
| `demo.viewer` | Consulta | `ViewerDemo!2026` |

Estas credenciais são públicas e demonstrativas, não segredos. Não as reutilize nem coloque dados empresariais reais neste banco.

| Alvo ou script | Comando | Finalidade |
|---|---|---|
| Aplicação local | `python app.py` | Iniciar interface e API JSON em loopback. |
| Testes unitários e HTTP | `python -m unittest discover -s tests -v` | Executar os testes automatizados isolados. |
| Inventário de escala | `python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv` | Gerar auditoria reproduzível arquivo a arquivo. |
| Caminho do banco | `CIRCULAR_ECONOMY_DB=<path>` | Selecionar arquivo SQLite local. |

| Configuração de build | Valor |
|---|---|
| Bundler web | Nenhum |
| Dependências Python em execução | Somente biblioteca padrão |
| Diretório de arquivos estáticos | `static/` |
| Endereço padrão | `127.0.0.1:8000` |

---

</details>
## 🧪 Testes Automatizados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

```mermaid
flowchart TB
  T1[Testes de validação do domínio]
  T2[Testes de autenticação e autorização]
  T3[Testes de persistência SQLite]
  T4[Testes de fluxo dos serviços]
  T5[Testes HTTP ponta a ponta]
  T6[Testes de relatório JSON e CSV]
  T7[Testes do auditor de escala]
  RUN[Descoberta de testes Python]
  T1 --> RUN
  T2 --> RUN
  T3 --> RUN
  T4 --> RUN
  T5 --> RUN
  T6 --> RUN
  T7 --> RUN
```

| Módulo de teste | Cobertura principal |
|---|---|
| `tests/test_domain.py` | Valores, unidades, períodos, papéis, qualidade e rejeição de entradas |
| `tests/test_auth.py` | Hash de senha, validade de sessão, CSRF, logout e revogação |
| `tests/test_persistence.py` | Esquema, repetição do seed, relações e transações |
| `tests/test_services.py` | Produtos, materiais, revisão, indicadores, metas e cenários |
| `tests/test_http_flow.py` | Login, autorização, CSRF, validação, downloads e erros HTTP |
| `tests/test_reporting.py` | Proveniência, snapshots, dados ausentes, JSON e CSV seguro |
| `tests/test_scale_audit.py` | Regras de linhas efetivas, exclusões e inventário do relatório |

### Executar os Testes

```powershell
python -m unittest discover -s tests -v
python -m compileall -q app.py auth.py database.py domain.py reporting.py seed.py services.py tests tools
node --check static/app.js
python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv
```

Node é opcional; sem ele, omita sua verificação. A aplicação não possui etapa separada de build. A compilação de bytecode Python checa sintaxe e só grava saída de cache ignorada.

| Verificação manual | Resultado esperado |
|---|---|
| Entrar com o analista sintético | Espaço abre com permissões de analista. |
| Criar produto, fornecedor e material | Composição e origem persistem. |
| Enviar evidência e revisar com outra conta | Decisão e ator aparecem no histórico. |
| Adicionar atividade compatível com fator | Indicador mostra período, método, versão e qualidade. |
| Salvar cenário com etapas sem cobertura | Resultado segue simulado e mantém lacunas visíveis. |
| Exportar JSON e CSV | Relatórios preservam proveniência e segurança de células. |

---

</details>
## 📊 Métricas & Monitoramento

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Não há coletor de telemetria externo. A revisão operacional usa banco, respostas da aplicação, saída dos testes, registros de cenários e auditoria reproduzível de código.

### Sinais em execução

| Sinal | Origem | Interpretação |
|---|---|---|
| Status HTTP e erro estruturado | Resposta da API | Resultado da requisição e falha de validação |
| Quantidade de eventos | Tabela `change_log` | Atividade de alterações registradas |
| Estado de revisão | `evidence.status` | Situação pendente, aprovada ou rejeitada |
| Qualidade do indicador | `indicators.quality` | Rótulo medido, estimado ou simulado |
| Completude do cenário | Campos salvos de cenário | Indica se há lacunas conhecidas |
| Proveniência do item | `scenario_items` | Fator, atividade e método usados |
| Metadados de versão do fator | `emission_factors` | Fonte, data, período, geografia e unidade |
| Revisão do esquema | `PRAGMA user_version` | Versão do banco instalada |
| Resumo dos testes | Saída de `unittest` | Verificação automatizada do comportamento |
| Auditoria dos arquivos-fonte | `tools/audit_scale.py` | Limite de linhas e total de arquivos do projeto |

### Métricas do código

| Medida | Valor verificado |
|---|---:|
| Arquivos próprios de código, teste e script examinados | 24 |
| Linhas efetivas de código nesses arquivos | 4.844 |
| Arquivos com ao menos 101 linhas efetivas | 24 |
| Arquivos abaixo de 101 linhas efetivas | 0 |
| Quantidade solicitada de arquivos aprovados | 1.001 |
| Limite solicitado de arquivos | Não atingido |

Linhas efetivas excluem linhas vazias e comentários; a ferramenta também exclui docstrings Python e itens não executáveis. Documentação, configuração, bancos, saída gerada, caches, dependências e artefatos de build ficam fora da contagem.

### Comandos de diagnóstico

```powershell
# Consultar a sessão e o estado de autenticação
Invoke-RestMethod http://127.0.0.1:8000/api/session
# Recriar a auditoria após alterações no código
python tools/audit_scale.py --output reports/SCALE_AUDIT.tsv
```

| Retorno ou saída | Significado |
|---|---|
| HTTP 200 | Consulta ou alteração concluída. |
| HTTP 400 | Corpo ou valor de domínio inválido. |
| HTTP 401 | Autenticação ausente ou expirada. |
| HTTP 403 | Papel, CSRF, origem ou host não autorizado. |
| HTTP 404 | Rota ou registro inexistente. |
| HTTP 409 | Requisição válida em conflito com regra do fluxo. |
| Auditoria saída 0 | Inventário executado; confira `file_target_met`. |
| Auditoria saída 1 com `--strict` | Um dos limites de escala não foi atingido. |

---

</details>
## ⚠️ Limitações Conhecidas

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

> [!IMPORTANT]
> Este repositório é uma demonstração local. Não é uma pegada verificada, uma avaliação completa de ciclo de vida nem um serviço contábil de produção.

| Categoria | Problema | Estado |
|---|---|---|
| Cobertura de fator | Só há fator britânico de combustão de gás natural | ➕ Intencional |
| Impactos de materiais | Não há fatores de produção ou benefício da reciclagem | ⚠️ Em aberto |
| Limite do ciclo de vida | Uso e fim de vida não estão modelados por completo | ⚠️ Em aberto |
| Incerteza | Fonte consultada não publica intervalo quantitativo | ➕ Intencional |
| Evidência | App guarda referência e checksum declarado, não o arquivo | ➕ Intencional |
| Alocação | Não existe motor por volume de produto | ⚠️ Em aberto |
| Acesso multi-tenant | Contas locais compartilham um banco | ⚠️ Em aberto |
| Proteção de dados | SQLite não é criptografado em repouso | ⚠️ Em aberto |
| Implantação | Não há configuração remota ou TLS | ➕ Intencional |
| Limite de escala | Auditoria confirma 24 arquivos, abaixo dos 1.001 | ⚠️ Em aberto |

> [!TIP]
> O próximo passo de maior valor é adicionar um fator somente depois de revisar e documentar valor publicado, escopo, unidades, incerteza e fonte.

---

</details>
