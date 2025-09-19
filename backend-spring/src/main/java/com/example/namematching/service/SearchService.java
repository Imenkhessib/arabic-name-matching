package com.example.namematching.service;

import com.example.namematching.entity.Person;
import com.example.namematching.model.*;
import com.example.namematching.repository.PersonRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Flux;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
public class SearchService {

    private static final Logger log = LoggerFactory.getLogger(SearchService.class);

    private final WebClient client = WebClient.builder()
            .baseUrl("http://localhost:8000") // FastAPI base URL
            .build();

    private final PersonRepository repo;
    private final ObjectMapper mapper = new ObjectMapper();

    // ---- Embedded DTO for /transliterate response ----
    public static record TransliterateResponse(String latin_name, String arabic_name) {}

    public SearchService(PersonRepository repo) {
        this.repo = repo;
    }

    public List<SearchItem> search(String q, boolean translit) {
        String needle = (q == null) ? "" : q.trim();

        // If toggle ON → convert to Arabic first
        if (translit && !needle.isBlank()) {
            TransliterateResponse tr = transliterate(needle);
            if (tr != null && tr.arabic_name() != null && !tr.arabic_name().isBlank()) {
                log.info("Transliteration applied: '{}' -> '{}'", needle, tr.arabic_name());
                needle = tr.arabic_name();   // use Arabic for the rest of the pipeline
            } else {
                log.warn("Transliteration failed/empty for '{}', falling back to raw input.", needle);
            }
        }
        // 1) Pull candidates from Postgres
        double minSim = 0.15;   // try 0.15–0.25; lower = more candidates
        int    limit  = 300;    // cap how many we send to FastAPI

        List<Person> rows = repo.trigramSearch(needle, minSim, limit);
        log.info("Trigram candidates fetched: {}", rows.size());

        // Optional fallback so user never sees an empty list
        if (rows.isEmpty()) {
            rows = repo.simpleSearch(needle, PageRequest.of(0, Math.min(limit, 200)));
            log.info("Fallback LIKE candidates fetched: {}", rows.size());
        }

        // 2) Build payload: keep only non-empty full names, cap to 300 while debugging
        var payload = rows.stream()
                .map(p -> new FastApiCandidate(p.getId(), p.getFullName()))
                .filter(c -> c.name() != null && !c.name().trim().isEmpty())
                .limit(300)
                .toList();

        var req = new RankRequest(needle, payload, 10, 0.10);

        // 3) Pretty-print JSON so you can paste it in Swagger (/api/rank)
        try {
            String json = mapper.writerWithDefaultPrettyPrinter().writeValueAsString(req);
            log.info("POST /api/rank payload:\n{}", json);
        } catch (Exception e) {
            log.warn("Failed to serialize payload for log", e);
        }

        // 4) Call FastAPI and log error response bodies (instead of a blind 500)
        Flux<RankedItem> rankedFlux = client.post()
                .uri("/api/rank")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(req)
                .exchangeToFlux(resp -> {
                    if (resp.statusCode().is2xxSuccessful()) {
                        return resp.bodyToFlux(RankedItem.class);
                    } else {
                        return resp.bodyToMono(String.class).flatMapMany(body -> {
                            log.error("FastAPI error {}: {}", resp.statusCode(), body);
                            return Flux.error(new RuntimeException("FastAPI error " + resp.statusCode() + ": " + body));
                        });
                    }
                });

        Map<Long, Person> byId = rows.stream()
                .collect(Collectors.toMap(Person::getId, p -> p));

        // 5) Map ranked results to Angular shape (preserve a tag if you add it later)
        List<SearchItem> out = rankedFlux
                .map(r -> {
                    var p = byId.get(r.id());
                    String tag = "db";
                    return new SearchItem(r.id(), r.name(), tag, r.score());
                })
                .collectList()
                .block();

        log.info("Ranked results returned: {}", (out != null ? out.size() : 0));
        return out;
    }

    // ---- New: call FastAPI /transliterate ----
    public TransliterateResponse transliterate(String name) {
        return client.get()
                .uri(uri -> uri.path("/transliterate")
                        .queryParam("name", name)
                        .build())
                .retrieve()
                .bodyToMono(TransliterateResponse.class)
                .block();
    }
}
