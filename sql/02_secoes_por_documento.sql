-- Junta as duas tabelas: seções vigentes por documento, com título e versão.
SELECT d.doc_id,
       d.titulo,
       d.versao,
       count(*) AS secoes
FROM chunks c
JOIN documentos d ON d.doc_id = c.doc_id
WHERE c.status = 'vigente'
GROUP BY d.doc_id, d.titulo, d.versao
ORDER BY d.doc_id;
