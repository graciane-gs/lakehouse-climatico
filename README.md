# Lakehouse Climático — Capitais Logísticas do Brasil (2025)

Pipeline de Engenharia de Dados End-to-End construído no **Databricks Free Edition** com **Delta Lake**, **Unity Catalog**, **Auto Loader**, **MERGE idempotente**, **Data Quality** e **Databricks Asset Bundles (DAB)**. Consome dados meteorológicos históricos reais da API pública **Open-Meteo (modelo ERA5)** para monitorar extremos térmicos e pluviométricos nas cinco principais capitais logísticas do Brasil ao longo de 2025.

## Sumário

- [1. Pergunta de Negócio e Escopo](#1-pergunta-de-negócio-e-escopo)
- [2. Arquitetura Medalhão e Fluxo de Dados](#2-arquitetura-medalhão-e-fluxo-de-dados)
- [3. Pré-requisitos e Início Rápido](#3-pré-requisitos-e-início-rápido)
- [4. Estrutura do Repositório](#4-estrutura-do-repositório)
- [5. Parametrização e Execução via CLI](#5-parametrização-e-execução-via-cli)
- [6. Catálogo de Dados e Contratos (Unity Catalog)](#6-catálogo-de-dados-e-contratos-unity-catalog)
- [7. Regras de Data Quality (Camada Silver)](#7-regras-de-data-quality-camada-silver)
- [8. Idempotência, Reprodutibilidade e Orquestração](#8-idempotência-reprodutibilidade-e-orquestração)

---

## 1. Pergunta de Negócio e Escopo

> **Pergunta central:** *Como se distribuem a frequência de ondas de calor ($\ge 32^\circ\text{C}$), eventos de chuva intensa ($\ge 30\text{ mm/dia}$) e os extremos climáticos anuais nas principais capitais logísticas do Brasil ao longo de 2025?*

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

```text
API Open-Meteo (60 requisições HTTP: 5 cidades × 12 meses · backoff exponencial)
   │
   ▼  [notebooks/bronze_ingestao.ipynb]
Volume Landing (/Volumes/clima/bronze/landing/historico/cidade=<uf>/ano=2025/mes=<mm>.json)
   │  └─ Gravação byte a byte após validação de contagem de dias contra o calendário
   ▼  Auto Loader (cloudFiles) + Checkpoints isolados por cidade
Camada Bronze: clima.bronze.historico_<cidade>_raw (5 tabelas · 12 linhas cada)
   │
   ▼  [notebooks/02_silver.ipynb]
Camada Silver: clima.silver.medicoes_diarias (1.825 linhas · Grão: 1 cidade + 1 dia)
   │  └─ Explosão paralela (arrays_zip) + 3 regras de Data Quality + MERGE idempotente
   ▼  [notebooks/03_gold.ipynb]
Camada Gold:
   ├── clima.gold.risco_climatico_mensal (60 linhas · Grão: cidade + mês)
   └── clima.gold.extremos_por_cidade (5 linhas · Grão: cidade)

   ## 📄 Licença

Distribuído sob a licença MIT. Consulte o repositório para mais detalhes.

## 🤖 Onde a IA errou

Durante o desenvolvimento deste projeto, a Inteligência Artificial (Gemini) foi utilizada como suporte (*pair programming*), mas exigiu revisão crítica e intervenções manuais em pontos específicos:

* **Extensão dos Notebooks no `databricks.yml`:** Na primeira versão do Asset Bundle, os caminhos em `notebook_path` foram sugeridos sem extensão, enquanto o Databricks Workspace versiona notebooks no formato `.ipynb` (`./notebooks/bronze_ingestao.ipynb`), exigindo ajuste explícito para que o deploy reconhecesse os arquivos.
* **Ordenação SQL na Camada Gold:** Na criação da tabela `clima.gold.extremos_por_cidade`, a IA sugeriu originalmente ordenar o resultado por `precipitacao_total_mm`, coluna que existia apenas na tabela mensal e não no `SELECT` da visão anual, sendo necessário corrigir para `ORDER BY maior_chuva_24h_mm DESC`.
* **Privacidade de E-mail no Git (`GH007`) e Caminhos no Terminal:** Ao realizar o primeiro *push* pelo Databricks Git folder, o GitHub bloqueou a operação devido à proteção de e-mail privado configurada na conta, além de diferenças de diretório inicial entre o Terminal Web do Databricks e o PowerShell local, exigindo ajuste manual de diretório (`cd`) e configuração de privacidade no GitHub.

## 👩🏽‍💻 Autora

**Graciane Santana**  
*Primeiro Projeto de Engenharia de Dados Pleno (Databricks & Unity Catalog)*

🔗 **GitHub:** [@graciane-gs](https://github.com/graciane-gs)  
💼 **LinkedIn:** [Conecte-se comigo](https://www.linkedin.com/in/graciane-santana)