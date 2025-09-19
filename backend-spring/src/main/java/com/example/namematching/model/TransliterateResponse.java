package com.example.namematching.model;

import com.fasterxml.jackson.annotation.JsonProperty;

public record TransliterateResponse(
        @JsonProperty("latin_name") String latinName,
        @JsonProperty("arabic_name") String arabicName
) {}