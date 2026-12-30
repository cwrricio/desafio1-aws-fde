-- Mesma consulta da 04, com o filtro de partição que o assistente usa.
SELECT doc_id, secao, texto
FROM chunks
WHERE status = 'vigente';
