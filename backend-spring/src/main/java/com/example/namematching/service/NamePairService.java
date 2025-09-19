package com.example.namematching.service;

import com.example.namematching.entity.NamePair;
import com.example.namematching.repository.NamePairRepository;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;

@Service
public class NamePairService {
    private final NamePairRepository repository;

    public NamePairService(NamePairRepository repository) {
        this.repository = repository;
    }

    public List<NamePair> getAll() {
        return repository.findAll();
    }

    public Optional<NamePair> findById(Long id) {
        return repository.findById(id);
    }

    public NamePair save(NamePair namePair) {
        return repository.save(namePair);
    }

    public List<NamePair> searchByName(String q) {
        return repository.findByFirstNameContainingIgnoreCaseOrLastNameContainingIgnoreCase(q, q);
    }

    /** Accepts a CSV with either header 'firstName,lastName' or raw rows: first,last */
    public Map<String, Object> importCsv(MultipartFile file) {
        int imported = 0;
        List<String> errors = new ArrayList<>();
        try (var br = new BufferedReader(new InputStreamReader(file.getInputStream(), StandardCharsets.UTF_8))) {
            String line;
            boolean headerSkipped = false;
            while ((line = br.readLine()) != null) {
                if (!headerSkipped && line.toLowerCase().contains("firstname")) { headerSkipped = true; continue; }
                String[] cols = line.split(",", -1);
                if (cols.length < 2) { errors.add("Bad row: " + line); continue; }
                String first = cols[0].trim();
                String last  = cols[1].trim();
                if (first.isEmpty() || last.isEmpty()) { errors.add("Empty name: " + line); continue; }
                repository.save(new NamePair(first, last));
                imported++;
            }
        } catch (Exception e) {
            errors.add("Exception: " + e.getMessage());
        }
        return Map.of("imported", imported, "errors", errors);
    }
}
