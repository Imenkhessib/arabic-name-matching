package com.example.namematching.model;

import java.util.List;

public record RankRequest(String query, List<FastApiCandidate> candidates, Integer top_k, Double threshold) {}
