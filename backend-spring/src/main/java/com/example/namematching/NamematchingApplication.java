package com.example.namematching;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
public class NamematchingApplication {

    public static void main(String[] args) {
        SpringApplication.run(NamematchingApplication.class, args);
    }

    @Bean
    public CommandLineRunner startupMessage() {
        return args -> {
            System.out.println("Application is running at http://localhost:8080");
        };
    }
}
