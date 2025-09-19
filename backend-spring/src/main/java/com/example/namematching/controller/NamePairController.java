package com.example.namematching.controller;

import com.example.namematching.entity.NamePair;
import com.example.namematching.service.NamePairService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "http://localhost:4200") // allows Angular dev server
public class NamePairController {

    private final NamePairService service;

    public NamePairController(NamePairService service) {
        this.service = service;
    }

    @GetMapping("/health")
    public ResponseEntity<String> health() {
        return ResponseEntity.ok("ok");
    }

    @GetMapping("/namepairs")
    public List<NamePair> getAll() {
        return service.getAll();
    }

    @GetMapping("/namepairs/{id}")
    public ResponseEntity<NamePair> getById(@PathVariable Long id) {
        return service.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping("/namepairs")
    public ResponseEntity<NamePair> create(@RequestBody NamePair np) {
        NamePair saved = service.save(np);
        return ResponseEntity.status(HttpStatus.CREATED).body(saved);
    }

    @GetMapping("/namepairs/search")
    public List<NamePair> search(@RequestParam("q") String q) {
        return service.searchByName(q);
    }

    @PostMapping("/namepairs/upload")
    public ResponseEntity<Map<String, Object>> uploadCsv(@RequestParam("file") MultipartFile file) {
        var result = service.importCsv(file);
        return ResponseEntity.ok(Map.of("imported", result.get("imported"), "errors", result.get("errors")));
    }
}
