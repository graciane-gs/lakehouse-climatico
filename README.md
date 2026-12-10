# Lakehouse Climático — Capitais Logísticas do Brasil (2025)

Pipeline de Engenharia de Dados End-to-End construído no **Databricks Free Edition** com **Delta Lake**, **Unity Catalog**, **Auto Loader**, **MERGE idempotente**, **Data Quality** e **Databricks Asset Bundles (DAB)**. Consome dados meteorológicos históricos reais da API pública **Open-Meteo (modelo ERA5)** para monitorar extremos térmicos e pluviométricos nas cinco principais capitais logísticas do Brasil ao longo de 2025.

🚀 **Dashboard Interativo em Produção:** [Acessar Lakehouse Climático](https://lakehouse-climatico.streamlit.app)

## 🛠️ Tecnologias Utilizadas

* **Plataforma & Governança:** Databricks (Serverless) e Unity Catalog (Delta Lake)
* **Linguagens:** Python (PySpark) e SQL
* **Ingestão & Orquestração:** Auto Loader (`cloudFiles`) e Databricks Asset Bundles (DAG de 11 tasks)
* **Visualização / Frontend:** Streamlit, Plotly e Databricks AI/BI Dashboard
* **Qualidade & CI/CD:** Pytest e GitHub Actions
* **Versionamento:** Git e GitHub

## Sumário

- [1. Pergunta de Negócio e Escopo](#1-pergunta-de-negócio-e-escopo)
- [2. Arquitetura Medalhão e Fluxo de Dados](#2-arquitetura-medalhão-e-fluxo-de-dados)
- [3. Pré-requisitos e Início Rápido](#3-pré-requisitos-e-início-rápido)
- [4. Estrutura do Repositório](#4-estrutura-do-repositório)
- [5. Parametrização e Execução via CLI](#5-parametrização-e-execução-via-cli)
- [6. Catálogo de Dados e Contratos (Unity Catalog)](#6-catálogo-de-dados-e-contratos-unity-catalog)
- [7. Regras de Data Quality (Camada Silver)](#7-regras-de-data-quality-camada-silver)
- [8. Idempotência, Reprodutibilidade e Orquestração](#8-idempotência-reprodutibilidade-e-orquestração)
- [9. Licença, Limitações da IA e Autoria](#9-licença-limitações-da-ia-e-autoria)

---

## 1. Pergunta de Negócio e Escopo

> **Pergunta central:** *Como se distribuem a frequência de ondas de calor (>= 32°C), eventos de chuva intensa (>= 30 mm/dia) e os extremos climáticos anuais nas principais capitais logísticas do Brasil ao longo de 2025?*

* **Fonte de Dados:** [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) (reanálise ERA5, pública, sem necessidade de API Key).
* **Recorte Temporal:** Ano completo de **2025** (`2025-01-01` a `2025-12-31`, 365 dias por cidade).
* **Recorte Geográfico (Fatias do Pipeline):** 5 capitais estratégicas de distribuição logística (`1.825` medições diárias consolidadas):

| Sigla (`cidade`) | Capital | Latitude | Longitude | Registros Bronze | Registros Silver |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `sp` | São Paulo | `-23.5505` | `-46.6333` | 12 arquivos (365 dias) | 365 linhas |
| `rj` | Rio de Janeiro | `-22.9068` | `-43.1729` | 12 arquivos (365 dias) | 365 linhas |
| `cwb` | Curitiba | `-25.4284` | `-49.2733` | 12 arquivos (365 dias) | 365 linhas |
| `mao` | Manaus | `-3.1190` | `-60.0217` | 12 arquivos (365 dias) | 365 linhas |
| `rec` | Recife | `-8.0476` | `-34.8770` | 12 arquivos (365 dias) | 365 linhas |

---

## 2. Arquitetura Medalhão e Fluxo de Dados

Todos os ativos de armazenamento, metadados e checkpoints são governados pelo **Unity Catalog** sob o catálogo `clima`:

```mermaid
flowchart TD
    A["🌐 API Open-Meteo<br/>(60 reqs HTTP: 5 cidades × 12 meses · backoff)"] -->|notebooks/bronze_ingestao.ipynb| B[("📂 Volume Landing<br/>/Volumes/clima/bronze/landing/...")]
    B -->|Auto Loader cloudFiles + Checkpoints| C[("🥉 Camada Bronze<br/>clima.bronze.historico_&lt;cidade&gt;_raw (5 tabelas)")]
    C -->|notebooks/02_silver.ipynb<br/>arrays_zip + 3 regras DQ + MERGE| D[("🥈 Camada Silver<br/>clima.silver.medicoes_diarias (1.825 linhas)")]
    D -->|notebooks/03_gold.ipynb| E[("🥇 Camada Gold<br/>risco_climatico_mensal (60) · extremos_por_cidade (5)")]
    E --> F["📊 Databricks AI/BI Dashboard"]
    E --> G["🚀 Streamlit Cloud (app.py)"]
```
---

## 3. Pré-requisitos e Início Rápido

### Pré-requisitos

* **Ambiente:** Workspace **Databricks Free Edition** (computação *Serverless*) com **Unity Catalog** habilitado.
* **Ferramentas Locais:** **Git**, **Python 3.11+** e **Databricks CLI** (`>= 0.220.0`) autenticada (`databricks configure` ou `databricks auth login`).

### Passo a passo para reproduzir do zero

**1. Clonar o repositório localmente (via HTTPS):**

```bash
git clone (https://github.com/graciane-gs/lakehouse-climatico.git)
cd lakehouse-climatico
```

**2. Criar a estrutura base no Unity Catalog (SQL Editor):**

```sql
CREATE CATALOG IF NOT EXISTS clima;
CREATE SCHEMA IF NOT EXISTS clima.bronze;
CREATE SCHEMA IF NOT EXISTS clima.silver;
CREATE SCHEMA IF NOT EXISTS clima.gold;

CREATE VOLUME IF NOT EXISTS clima.bronze.landing;
CREATE VOLUME IF NOT EXISTS clima.bronze.checkpoints;
```

**3. Validar, implantar e executar o pipeline (Databricks Asset Bundles):**

*(Os comandos abaixo utilizam o perfil padrão configurado na sua Databricks CLI; caso utilize um perfil nomeado no seu `~/.databrickscfg`, adicione `-p <SEU_PERFIL>` ao final dos comandos)*:

```bash
databricks bundle validate
databricks bundle deploy
databricks bundle run pipeline_climatico
```

*(Opcional — teste de idempotência sem nova extração HTTP)*:
```bash
databricks bundle run pipeline_climatico --params extrair=nao
```

**4. Executar testes unitários e o Dashboard Localmente (Opcional):**

```bash
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt pytest
pytest -v
streamlit run app.py
```

## 4. Estrutura do Repositório

```text
lakehouse-climatico/
├── .github/
│   └── workflows/
│       └── ci.yml                    # Pipeline de CI (GitHub Actions) com testes automatizados
├── LICENSE                           # Licença MIT
├── Makefile                          # Atalhos operacionais de CLI (bundle, app e testes)
├── README.md                         # Documentação arquitetural e operacional do projeto
├── app.py                            # Aplicação web interativa (Streamlit) consumindo métricas Gold
├── databricks.yml                    # Definição declarativa do Asset Bundle e DAG do Job (11 tasks)
├── requirements.txt                  # Dependências Python da camada de visualização (Streamlit)
├── docs/
│   ├── execucao_job_databricks.png   # Evidência visual da execução bem-sucedida das 11 tasks
│   └── dashboard_climatico.png       # Evidência visual do AI/BI Dashboard publicado
├── notebooks/
│   ├── bronze_ingestao.ipynb         # Extração da API Open-Meteo (com retry/backoff) + Auto Loader
│   ├── 02_silver.ipynb               # Normalização (arrays_zip), contrato de schema, 3 regras de DQ e MERGE
│   └── 03_gold.ipynb                 # Agregações analíticas (SQL) e auditoria de integridade Gold vs. Silver
├── sql/
│   ├── 01_risco_climatico_mensal.sql # DDL/DML da tabela Gold mensal
│   ├── 02_extremos_por_cidade.sql    # DDL/DML da tabela Gold de recordes anuais
│   └── 03_analises_negocio.sql       # Queries analíticas de negócio (Window Functions e auditoria)
└── tests/
    └── test_qualidade_dados.py       # Testes unitários das regras de Data Quality e hash SHA-256
```

## 5. Parametrização e Execução via CLI

Os notebooks e o Job `pipeline_climatico` são orientados por parâmetros (*widgets*), permitindo reprocessar fatias isoladas sem rebaixar dados da API:

| Parâmetro | Valores Aceitos | Padrão | Descrição |
| :--- | :--- | :---: | :--- |
| `cidade` | `sp`, `rj`, `cwb`, `mao`, `rec` | `sp` | Define a capital processada e isola caminhos de landing, checkpoint e tabela Bronze |
| `ano` | Ano numérico (ex.: `2025`) | `2025` | Ano de referência para consulta na API histórica e particionamento na landing |
| `extrair` | `sim`, `nao` | `nao` (Job) | Se `sim`, consulta a API Open-Meteo; se `nao`, reprocessa apenas os JSONs já salvos no Volume |

### Exemplos de execução via Databricks CLI

    # Reprocessar todo o pipeline (Bronze -> Silver -> Gold) lendo apenas arquivos já salvos na landing
    databricks bundle run pipeline_climatico -t dev --params extrair=nao

    # Executar ingestão completa buscando novamente os dados da API Open-Meteo
    databricks bundle run pipeline_climatico -t dev --params extrair=sim

---

## 6. Catálogo de Dados e Contratos (Unity Catalog)

### Camada Bronze (`clima.bronze.historico_<cidade>_raw`)
* **Formato:** Delta Lake gerenciado (5 tabelas isoladas por cidade).
* **Grão:** 1 linha por arquivo mensal JSON (`12` linhas por tabela).
* **Metadados de Auditoria:** `cidade`, `cidade_nome`, `_ingested_at` (timestamp de carga) e `_source_file` (`_metadata.file_path`).

### Camada Silver (`clima.silver.medicoes_diarias`)
* **Formato:** Delta Lake com **Change Data Feed** (`delta.enableChangeDataFeed = true`) e `COMMENT` em todas as colunas.
* **Grão e Chave Primária:** 1 linha por `(cidade, data)` (`PRIMARY KEY (cidade, data)`).

| Coluna | Tipo | Descrição |
| :--- | :---: | :--- |
| `cidade` | `STRING` | Sigla da capital (`sp`, `rj`, `cwb`, `mao`, `rec`) — **PK** |
| `cidade_nome` | `STRING` | Nome completo da capital |
| `data` | `DATE` | Data da medição diária no fuso `America/Sao_Paulo` — **PK** |
| `temp_max_c` | `DOUBLE` | Temperatura máxima diária registrada a 2 metros (°C) |
| `temp_min_c` | `DOUBLE` | Temperatura mínima diária registrada a 2 metros (°C) |
| `amplitude_termica_c` | `DOUBLE` | Diferença diária calculada (`temp_max_c - temp_min_c`) (°C) |
| `precipitacao_mm` | `DOUBLE` | Precipitação total acumulada no dia (mm) |
| `vento_max_kmh` | `DOUBLE` | Velocidade máxima da rajada de vento a 10 metros (km/h) |
| `dq_status` | `STRING` | Indicador de qualidade do registro (`OK` ou `ALERTA_AMPLITUDE`) |
| `hash_metricas` | `STRING` | Hash `SHA-256` das métricas climáticas para detecção de alterações no `MERGE` |
| `atualizado_em` | `TIMESTAMP` | Timestamp da última inserção ou atualização na camada Silver |

### Camada Gold
1. **`clima.gold.risco_climatico_mensal` (60 linhas — Grão: `cidade` + `mes`):**
   Consolida `dias_medidos`, `temp_max_media_c`, `temp_max_absoluta_c`, `precipitacao_total_mm`, `dias_calor_extremo` (>= 32°C) e `dias_chuva_intensa` (>= 30 mm).
2. **`clima.gold.extremos_por_cidade` (5 linhas — Grão: `cidade`):**
   Consolida `total_dias`, `recorde_calor_c`, `recorde_frio_c`, `maior_amplitude_dia_c`, `maior_chuva_24h_mm`, `rajada_vento_max_kmh` e `pct_dias_secos`.

---

## 7. Regras de Data Quality (Camada Silver)

Antes de executar o `MERGE` na camada Silver, o notebook `02_silver.ipynb` aplica e contabiliza três regras explícitas baseadas no domínio físico dos dados:

| Regra | Expressão Validada | Ação em Caso de Violação | Justificativa Técnica |
| :--- | :--- | :--- | :--- |
| **1. Integridade de Chave** | `cidade IS NOT NULL AND data IS NOT NULL` | **Falhar o Job** (`assert`) | Impede corrupção de chave primária ou registros órfãos na tabela consolidada |
| **2. Coerência Térmica** | `temp_max_c >= temp_min_c` | **Marcar flag** (`dq_status = 'ALERTA_AMPLITUDE'`) | Preserva o dado para rastreabilidade e auditoria sem descartar a série histórica |
| **3. Plausibilidade Pluviométrica** | `0 <= precipitacao_mm <= 500` | **Filtrar registro inválido** antes do `MERGE` | Descarta anomalias de sensor fisicamente impossíveis (mm/dia) que distorceriam médias e somas na Gold |

---

## 8. Idempotência, Reprodutibilidade e Orquestração

* **Idempotência na Bronze:** O *Auto Loader* (`cloudFiles`) mantém diretórios de *checkpoint* e *_schema* isolados por cidade (`/Volumes/clima/bronze/checkpoints/historico_<cidade>`). Reexecuções sem novos arquivos resultam em **`0` linhas inseridas**.
* **Idempotência na Silver (`MERGE` com Hash):** Como a API histórica não disponibiliza um timestamp individual de revisão por dia, o pipeline calcula um `hash_metricas` (`SHA-256`) concatenando temperatura máxima, mínima, precipitação e vento. O comando `MERGE INTO` executa `UPDATE` apenas quando `s.hash_metricas <> t.hash_metricas`, garantindo **`0` linhas inseridas e `0` atualizadas** em reexecuções idênticas.
* **Auditoria Gold vs. Silver:** O notebook `03_gold.ipynb` executa automaticamente uma consulta de reconciliação verificando se a soma de `dias_medidos` (Gold Mensal) e `total_dias` (Gold Extremos) corresponde exatamente aos `365` dias por cidade na Silver.
* **Prevenção de Concorrência no `databricks.yml`:** As 5 tarefas de ingestão Bronze rodam em paralelo (tabelas e checkpoints independentes), enquanto as 5 tarefas da Silver são encadeadas sequencialmente (`depends_on`) para evitar `ConcurrentAppendException` durante escritas simultâneas na tabela Delta `clima.silver.medicoes_diarias`.

### Evidência de Execução (Databricks Workflows)

![Execução do Pipeline Climático](docs/execucao_job_databricks.png)

### Dashboard Analítico (Databricks AI/BI)

![Dashboard Climático](docs/dashboard_climatico.png)

### Principais Insights de Negócio (Camada Gold — 2025)

* **Pico térmico:** Rio de Janeiro registrou a maior máxima absoluta ($39,4^\circ\text{C}$) e concentrou o maior volume de dias de calor extremo ($\ge 32^\circ\text{C}$) entre janeiro e fevereiro.
* **Sazonalidade pluviométrica:** Recife apresentou o maior evento extremo de chuva em 24h ($63,2\text{ mm}$) e o menor percentual de dias secos ($2,5\%$), enquanto Manaus concentrou os maiores acumulados mensais de precipitação no último trimestre.
* **Estabilidade logística:** Curitiba apresentou a menor temperatura mínima ($0,5^\circ\text{C}$) e nenhum episódio de calor extremo ao longo de 2025.

---

### Rastreabilidade Técnica e Evidências de Entrega

| Requisito Técnico | Implementação no Projeto (`lakehouse-climatico`) | Evidência / Artefato | Status |
| :--- | :--- | :--- | :---: |
| **1. Fonte de Dados & Pergunta de Negócio** | Extração histórica de variáveis climáticas (2025) via API pública **Open-Meteo (ERA5)** para análise de risco e extremos climáticos em 5 capitais logísticas brasileiras (Curitiba, Manaus, Recife, Rio de Janeiro e São Paulo), fatiada por cidade/mês (60 requisições com *backoff*) e chave única por `(cidade, data)`. | `notebooks/bronze_ingestao.ipynb` e Seção 1 do `README.md` | ✅ |
| **2. Governança & Unity Catalog** | Organização completa sob o catálogo `clima` no **Unity Catalog**, isolando schemas (`bronze`, `silver`, `gold`), volumes de *landing* (`/Volumes/clima/bronze/landing/...`) e checkpoints dedicados por cidade, com repositório público conectado via Git folder. | Unity Catalog (`clima.*`) e GitHub (`graciane-gs/lakehouse-climatico`) | ✅ |
| **3. Ingestão Parametrizada (Camada Bronze)** | Notebook parametrizado com ingestão incremental via **Auto Loader (`cloudFiles`)**, checkpoints isolados por fatia e validação de idempotência (0 linhas novas adicionadas em reprocessamento). | `notebooks/bronze_ingestao.ipynb` e tabelas `clima.bronze.historico_<cidade>_raw` (5 tabelas) | ✅ |
| **4. Tratamento, Data Quality & Idempotência (Camada Silver)** | Tipagem explícita, desaninhamento (`arrays_zip`), aplicação e contabilização de **3 regras de Data Quality** (coerência térmica, plausibilidade pluviométrica e integridade de chaves) e carga via **`MERGE` idempotente** (0 linhas alteradas na 2ª execução). | `notebooks/02_silver.ipynb` e tabela `clima.silver.medicoes_diarias` (1.825 registros diários) | ✅ |
| **5. Modelagem Analítica & Auditoria (Camada Gold)** | Criação de **2 tabelas Gold** documentadas com `COMMENT` respondendo diretamente às perguntas de negócio sobre risco mensal e extremos anuais, acompanhadas de queries de reconciliação contra a Silver. | `notebooks/03_gold.ipynb`, `clima.gold.risco_climatico_mensal` (60 linhas) e `clima.gold.extremos_por_cidade` (5 linhas) | ✅ |
| **6. Orquestração & Infrastructure as Code** | Pipeline orquestrado declarativamente via **Databricks Asset Bundles** (11 tasks encadeadas por cidade até Silver e Gold), validado e executado com sucesso no Databricks Workflows. | `databricks.yml` e execução verde no Databricks Workflows | ✅ |
| **7. Qualidade de Código, CI/CD & Visualização** | Automação de linting (**Ruff** / PEP 8) e testes unitários de Data Quality (**Pytest**) no **GitHub Actions**, além de dashboard interativo em produção no **Streamlit Cloud** e documentação técnica com diagrama **Mermaid**. | `.github/workflows/ci.yml`, `tests/test_qualidade_dados.py`, `app.py` (`lakehouse-climatico.streamlit.app`) e `README.md` | ✅ |
---

## 9. Licença, Limitações da IA e Autoria

### 📄 Licença

Distribuído sob a licença MIT. Consulte o repositório para mais detalhes.

### 🤖 Onde a IA errou

Durante o desenvolvimento deste projeto, a Inteligência Artificial (Gemini) foi utilizada como suporte (*pair programming*), mas exigiu revisão crítica e intervenções manuais em pontos específicos:

* **Extensão dos Notebooks no `databricks.yml`:** Na primeira versão do Asset Bundle, os caminhos em `notebook_path` foram sugeridos sem extensão, enquanto o Databricks Workspace versiona notebooks no formato `.ipynb` (`./notebooks/bronze_ingestao.ipynb`), exigindo ajuste explícito para que o deploy reconhecesse os arquivos.
* **Ordenação SQL na Camada Gold:** Na criação da tabela `clima.gold.extremos_por_cidade`, a IA sugeriu originalmente ordenar o resultado por `precipitacao_total_mm`, coluna que existia apenas na tabela mensal e não no `SELECT` da visão anual, sendo necessário corrigir para `ORDER BY maior_chuva_24h_mm DESC`.
* **Privacidade de E-mail no Git (`GH007`) e Caminhos no Terminal:** Ao realizar o primeiro *push* pelo Databricks Git folder, o GitHub bloqueou a operação devido à proteção de e-mail privado configurada na conta, além de diferenças de diretório inicial entre o Terminal Web do Databricks e o PowerShell local, exigindo ajuste manual de diretório (`cd`) e configuração de privacidade no GitHub.
* **Formatação de Blocos Aninhados no Markdown:** Na geração inicial do `README.md`, blocos de código internos quebraram o fechamento do Markdown e desformataram a visualização no GitHub, exigindo ajuste para recuo padrão de 4 espaços.

### 👩🏽‍💻 Autora

**Graciane Santana**  
*Primeiro Projeto de Engenharia de Dados Pleno (Databricks & Unity Catalog)*

🔗 **GitHub:** [@graciane-gs](https://github.com/graciane-gs)  
💼 **LinkedIn:** [Conecte-se comigo](https://www.linkedin.com/in/graciane-santana)