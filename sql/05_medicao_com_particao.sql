-- Mesma consulta da 04, com o filtro de partição: só documentos vigentes, como na 02.
SELECT doc_id, secao, texto
FROM chunks
WHERE status = 'vigente';
