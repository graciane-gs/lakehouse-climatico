CREATE OR REPLACE TABLE clima.gold.extremos_por_cidade
COMMENT 'Recordes climáticos anuais e índice de dias secos por capital logística em 2025 (grão: cidade)'
AS
SELECT
  cidade,
  cidade_nome,
  COUNT(*) AS total_dias,
  ROUND(MAX(temp_max_c), 2) AS recorde_calor_c,
  ROUND(MIN(temp_min_c), 2) AS recorde_frio_c,
  ROUND(MAX(amplitude_termica_c), 2) AS maior_amplitude_dia_c,
  ROUND(MAX(precipitacao_mm), 2) AS maior_chuva_24h_mm,
  ROUND(MAX(vento_max_kmh), 2) AS rajada_vento_max_kmh,
  ROUND(100.0 * SUM(CASE WHEN precipitacao_mm = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_dias_secos
FROM clima.silver.medicoes_diarias
GROUP BY cidade, cidade_nome
ORDER BY maior_chuva_24h_mm DESC;