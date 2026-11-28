package br.unoesc.pixelrent.web;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Ponto de entrada da aplicação web (Spring Boot).
 */
@SpringBootApplication(scanBasePackages = "br.unoesc.pixelrent")
public class PixelRentWebApplication {

    /**
     * Inicia a aplicação web.
     *
     * @param args argumentos repassados ao Spring Boot
     */
    public static void main(String[] args) {
        SpringApplication.run(PixelRentWebApplication.class, args);
    }
}