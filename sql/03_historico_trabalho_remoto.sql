-- Junta as duas tabelas: como a regra de trabalho remoto mudou entre a versão revogada e a vigente.
SELECT d.doc_id,
       d.vigencia_inicio,
       c.status,
       c.texto
FROM chunks c
JOIN documentos d ON d.doc_id = c.doc_id
WHERE c.secao = 'Regra de trabalho remoto'
ORDER BY d.vigencia_inicio;
