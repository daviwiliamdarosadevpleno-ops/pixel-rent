-- ============================================================================
-- PIXEL RENT - 03 - PROPOSTA DE AJUSTE DAS PERMISSOES DO ADMINISTRADOR
--
-- *** PROPOSTA: NAO FOI APLICADA AOS BANCOS DA EQUIPE ***
-- (pixelrent e pixelrent_restore). Aplicar somente com autorizacao da equipe,
-- e primeiro num banco de testes (pixelrent_web_test).
--
-- Validacao: o GitHub Actions (.github/workflows/testes.yml) aplica este script
-- num banco descartavel, confirma que o TRUNCATE passa a ser recusado e roda de
-- novo os testes de escrita.
--
-- PARTE 1 - Administrador sem TRUNCATE, REFERENCES e TRIGGER
--
-- Problema: o script da estrutura concede GRANT ALL ao grp_admin nas tabelas.
-- O ALL inclui privilegios que a aplicacao nunca usa:
--   TRUNCATE    apaga todas as linhas de uma tabela de uma vez e NAO dispara
--               as triggers de linha. Uma locacao apagada assim nao seria
--               registrada em auditoria_locacao pela trg_auditar_locacao.
--   REFERENCES  permite criar chaves estrangeiras apontando para as tabelas.
--   TRIGGER     permite criar triggers nas tabelas.
-- (Limitacao ja descrita na secao 7 de docs/politicas-de-acesso.md.)
--
-- O DELETE foi mantido: toda exclusao em locacao e registrada pela trigger
-- trg_auditar_locacao (AFTER INSERT OR DELETE OR UPDATE), e os testes de
-- escrita usam o perfil administrador para apagar os proprios registros.
--
-- Para desfazer:
--   GRANT TRUNCATE, REFERENCES, TRIGGER ON ALL TABLES IN SCHEMA public TO grp_admin;
-- ============================================================================

BEGIN;

REVOKE TRUNCATE, REFERENCES, TRIGGER
    ON ALL TABLES IN SCHEMA public
    FROM grp_admin;

-- ============================================================================
-- PARTE 2 (opcional) - Grupo somente para consultar a auditoria
--
-- Quem receber este grupo le auditoria_locacao e nada mais. O script nao cria
-- usuario de login. Para usar, por exemplo:
--   CREATE ROLE usr_auditor LOGIN IN ROLE grp_auditor;
--   \password usr_auditor
-- ============================================================================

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
