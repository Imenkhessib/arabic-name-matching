package com.example.namematching.controller;

import com.example.namematching.model.SearchItem;
import com.example.namematching.service.SearchService;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "http://localhost:4200") // allow Angular dev server
public class SearchController {

    private final SearchService service;

    public SearchController(SearchService service) {
        this.service = service;
    }

    @GetMapping("/search")
    public List<SearchItem> search(
            @RequestParam(defaultValue = "") String q,
            @RequestParam(defaultValue = "false") boolean translit) {

        System.out.println("[/api/search] q=" + q + " translit=" + translit); // 🔎
        // Delegates to service → which calls FastAPI
        return service.search(q, translit);
    }

    @GetMapping("/transliterate")
    public SearchService.TransliterateResponse transliterate(@RequestParam String name) {
        return service.transliterate(name);
    }
}
