package br.unoesc.pixelrent.model;

/**
 * Cliente ativo oferecido no formulário de locação.
 *
 * @param idCliente identificador do cliente
 * @param nome nome exibido na lista
 */
public record ClienteOpcaoLocacao(int idCliente, String nome) { }
