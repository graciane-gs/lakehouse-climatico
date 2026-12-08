-- 1. Ranking dos meses mais críticos de chuva intensa por capital (Window Function)
SELECT
  cidade_nome,
  ano_mes,
  precipitacao_total_mm,
  dias_chuva_intensa,
  RANK() OVER (PARTITION BY cidade ORDER BY precipitacao_total_mm DESC) AS ranking_chuva_cidade
FROM clima.gold.risco_climatico_mensal
QUALIFY ranking_chuva_cidade <= 3
ORDER BY cidade_nome, ranking_chuva_cidade;

-- 2. Comparativo de risco logístico anual (Calor Extremo vs. Chuva Intensa)
SELECT
  e.cidade_nome,
  e.recorde_calor_c,
  e.maior_chuva_24h_mm,
  e.pct_dias_secos,
  SUM(m.dias_calor_extremo) AS total_dias_calor_extremo,
  SUM(m.dias_chuva_intensa) AS total_dias_chuva_intensa
FROM clima.gold.extremos_por_cidade e
JOIN clima.gold.risco_climatico_mensal m
  ON e.cidade = m.cidade
GROUP BY e.cidade_nome, e.recorde_calor_c, e.maior_chuva_24h_mm, e.pct_dias_secos
ORDER BY total_dias_chuva_intensa DESC;

-- 3. Auditoria de integridade (Gold vs. Silver)
SELECT
  'Silver' AS camada, COUNT(*) AS total_registros FROM clima.silver.medicoes_diarias
UNION ALL
SELECT
  'Gold Mensal' AS camada, SUM(dias_medidos) AS total_registros FROM clima.gold.risco_climatico_mensal
UNION ALL
SELECT
  'Gold Extremos' AS camada, SUM(total_dias) AS total_registros FROM clima.gold.extremos_por_cidade;