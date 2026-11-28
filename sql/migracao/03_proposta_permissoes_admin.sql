-- ============================================================
-- PIXEL RENT - 03 - PROPOSTA DE AJUSTE DAS PERMISSOES
--
-- *** PROPOSTA: NAO FOI APLICADA AOS BANCOS DA EQUIPE ***
-- (pixelrent e pixelrent_restore). Aplicar somente com autorizacao
-- da equipe, primeiro em pixelrent_web_test.
--
-- Validacao: o GitHub Actions (.github/workflows/testes.yml) aplica
-- este script num banco descartavel, confirma que o TRUNCATE passa
-- a ser recusado e roda de novo os testes de escrita.
--
-- PARTE 1 - Administrador sem TRUNCATE, REFERENCES e TRIGGER
--
-- Diagnostico: o dump concede GRANT ALL ao grp_admin. ALL inclui
-- privilegios que a aplicacao nunca usa:
--   TRUNCATE   apaga todas as linhas da tabela de uma vez e NAO
--              dispara triggers de linha, entao uma locacao apagada
--              assim nao seria registrada em auditoria_locacao.
--   REFERENCES permite criar chaves estrangeiras apontando para as
--              tabelas.
--   TRIGGER    permite criar triggers nas tabelas.
--
-- O DELETE foi mantido: toda exclusao em locacao fica registrada pela
-- trigger trg_auditar_locacao, e os testes de escrita usam o perfil
-- administrador para apagar os proprios registros de teste.
--
-- Para desfazer:
--   GRANT TRUNCATE, REFERENCES, TRIGGER
--      ON ALL TABLES IN SCHEMA public TO grp_admin;
-- ============================================================

BEGIN;

REVOKE TRUNCATE, REFERENCES, TRIGGER
    ON ALL TABLES IN SCHEMA public
    FROM grp_admin;

-- ============================================================
-- PARTE 2 (opcional) - Grupo somente para consultar a auditoria
--
-- Atende ao item do backlog "perfil exclusivo para consulta de
-- auditoria": quem receber este grupo le auditoria_locacao e nada
-- mais. Nao cria usuario de login; para usar:
--   CREATE ROLE usr_auditor LOGIN IN ROLE grp_auditor;
--   \password usr_auditor
-- ============================================================

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'grp_auditor') THEN
        CREATE ROLE grp_auditor NOLOGIN;
    END IF;
END
$$;

GRANT USAGE ON SCHEMA public TO grp_auditor;
GRANT SELECT ON TABLE public.auditoria_locacao TO grp_auditor;

COMMIT;
