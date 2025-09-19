package com.example.namematching.repository;

import com.example.namematching.entity.NamePair;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface NamePairRepository extends JpaRepository<NamePair, Long> {
    List<NamePair> findByFirstNameContainingIgnoreCaseOrLastNameContainingIgnoreCase(String s1, String s2);
}
