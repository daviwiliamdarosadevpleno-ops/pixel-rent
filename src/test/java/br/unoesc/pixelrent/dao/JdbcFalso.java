package br.unoesc.pixelrent.dao;

import java.lang.reflect.Proxy;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.util.ArrayList;
import java.util.List;

/**
 * Conexão JDBC falsa para testes sem banco: registra cada SQL preparado e os parâmetros
 * definidos, e faz {@code executeUpdate} retornar 1.
 */
final class JdbcFalso {

    /** Um comando preparado e os parâmetros recebidos, como texto ("1=valor", "3=NULL"). */
    record Comando(String sql, List<String> parametros) { }

    final List<Comando> comandos = new ArrayList<>();

    Connection conexao() {
        return (Connection) Proxy.newProxyInstance(getClass().getClassLoader(), new Class<?>[] {Connection.class},
                (p, metodo, args) -> {
                    if (metodo.getName().equals("prepareStatement")) {
                        Comando comando = new Comando((String) args[0], new ArrayList<>());
                        comandos.add(comando);
                        return comando(comando);
                    }
                    throw new UnsupportedOperationException(metodo.getName());
                });
    }

    private PreparedStatement comando(Comando comando) {
        return (PreparedStatement) Proxy.newProxyInstance(getClass().getClassLoader(), new Class<?>[] {PreparedStatement.class},
                (p, metodo, args) -> {
                    String nome = metodo.getName();
                    if (nome.equals("setNull")) {
                        comando.parametros().add(args[0] + "=NULL");
                        return null;
                    }
                    if (nome.startsWith("set")) {
                        comando.parametros().add(args[0] + "=" + args[1]);
                        return null;
                    }
                    if (nome.equals("executeUpdate")) return 1;
                    if (nome.equals("close")) return null;
                    throw new UnsupportedOperationException(nome);
                });
    }
}
