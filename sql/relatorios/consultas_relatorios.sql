-- ============================================================
-- PIXEL RENT - CONSULTAS SQL PARA RELATORIOS
-- Banco de dados: pixelrent
-- Objetivo: demonstrar consultas com views, JOINs e agregacoes.
-- ============================================================

-- 1. Catalogo de midias disponiveis
SELECT *
FROM public.vw_catalogo_disponivel
ORDER BY titulo, plataforma;

-- 2. Locacoes ativas
SELECT *
FROM public.vw_locacoes_ativas
ORDER BY prazo_devolucao, cliente;

-- 3. Locacoes atrasadas
SELECT *
FROM public.vw_locacoes_atrasadas
ORDER BY dias_atraso DESC, cliente;

-- 4. Historico de locacoes dos clientes
SELECT *
FROM public.vw_historico_cliente
ORDER BY cliente, data_locacao DESC;

-- 5. Jogos mais alugados
SELECT *
FROM public.vw_jogos_mais_alugados
ORDER BY vezes_alugado DESC, titulo;

-- 6. Faturamento mensal
SELECT *
FROM public.vw_faturamento_mensal
ORDER BY mes DESC;

-- 7. Relatorio de locacoes por cliente (JOIN e agregacao)
SELECT
    c.id_cliente,
    c.nome AS cliente,
    COUNT(DISTINCT l.id_locacao) AS total_locacoes,
    COALESCE(SUM(l.valor_total), 0) AS valor_total_locado
FROM public.cliente c
LEFT JOIN public.locacao l
    ON l.id_cliente = c.id_cliente
GROUP BY c.id_cliente, c.nome
ORDER BY total_locacoes DESC, cliente;
