package br.unoesc.pixelrent.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Garante que a extração de {@link CatalogoNomeDao} não mudou nenhuma instrução SQL de
 * {@link GeneroDao} e {@link PlataformaDao}. Os textos esperados são cópias literais das
 * constantes que existiam em cada DAO antes da refatoração.
 */
class CatalogoNomeDaoTest {

    @Test
    void generoDaoGeraExatamenteOMesmoSqlDeAntes() {
        List<String> esperado = List.of("""
                SELECT id_genero, nome
                  FROM public.genero
                 WHERE (? = TRUE OR nome ILIKE ?)
                 ORDER BY nome, id_genero
                """, """
                SELECT id_genero, nome
                  FROM public.genero
                 WHERE id_genero = ?
                """, """
                INSERT INTO public.genero (nome)
                VALUES (?)
                RETURNING id_genero, nome
                """, """
                UPDATE public.genero
                   SET nome = ?
                 WHERE id_genero = ?
                RETURNING id_genero, nome
                """,
                "DELETE FROM public.genero WHERE id_genero = ?");
        assertEquals(esperado, new GeneroDao().instrucoesSql());
    }

    @Test
    void plataformaDaoGeraExatamenteOMesmoSqlDeAntes() {
        List<String> esperado = List.of("""
                SELECT id_plataforma, nome
                  FROM public.plataforma
                 WHERE (? = TRUE OR nome ILIKE ?)
                 ORDER BY nome, id_plataforma
                """, """
                SELECT id_plataforma, nome
                  FROM public.plataforma
                 WHERE id_plataforma = ?
                """, """
                INSERT INTO public.plataforma (nome)
                VALUES (?)
                RETURNING id_plataforma, nome
                """, """
                UPDATE public.plataforma
                   SET nome = ?
                 WHERE id_plataforma = ?
                RETURNING id_plataforma, nome
                """,
                "DELETE FROM public.plataforma WHERE id_plataforma = ?");
        assertEquals(esperado, new PlataformaDao().instrucoesSql());
    }

    @Test
    void recusaIdentificadorQueNaoSejaNomeSimples() {
        assertThrows(IllegalArgumentException.class,
                () -> new CatalogoNomeDao("genero; DROP TABLE x", "id_genero", "o gênero cadastrado") { });
        assertThrows(IllegalArgumentException.class,
                () -> new CatalogoNomeDao("genero", "id genero", "o gênero cadastrado") { });
    }
}
