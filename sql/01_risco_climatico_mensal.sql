CREATE OR REPLACE TABLE clima.gold.risco_climatico_mensal
COMMENT 'Agregação mensal de temperatura, precipitação e eventos extremos por capital (grão: cidade + mês)'
AS
SELECT
  cidade,
  cidade_nome,
  DATE_FORMAT(data, 'yyyy-MM') AS ano_mes,
  MONTH(data) AS mes,
  COUNT(*) AS dias_medidos,
  ROUND(AVG(temp_max_c), 2) AS temp_max_media_c,
  ROUND(MAX(temp_max_c), 2) AS temp_max_absoluta_c,
  ROUND(MIN(temp_min_c), 2) AS temp_min_absoluta_c,
  ROUND(SUM(precipitacao_mm), 2) AS precipitacao_total_mm,
  SUM(CASE WHEN temp_max_c >= 32.0 THEN 1 ELSE 0 END) AS dias_calor_extremo,
  SUM(CASE WHEN precipitacao_mm >= 30.0 THEN 1 ELSE 0 END) AS dias_chuva_intensa
FROM clima.silver.medicoes_diarias
GROUP BY cidade, cidade_nome, DATE_FORMAT(data, 'yyyy-MM'), MONTH(data)
ORDER BY cidade, ano_mes;