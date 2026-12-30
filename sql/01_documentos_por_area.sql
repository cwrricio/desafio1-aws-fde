-- Quantos documentos cada área mantém e quantos estão revogados.
SELECT area_responsavel,
       count(*) AS documentos,
       count_if(status = 'revogada') AS revogados
FROM documentos
GROUP BY area_responsavel
ORDER BY documentos DESC, area_responsavel;
