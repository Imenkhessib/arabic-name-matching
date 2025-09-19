// src/main/java/com/example/namematching/repository/PersonRepository.java
package com.example.namematching.repository;

import com.example.namematching.entity.Person;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.*;
import org.springframework.data.repository.query.Param;

import java.util.List;

public interface PersonRepository extends JpaRepository<Person, Long> {

    @Query("""
    SELECT p FROM Person p
    WHERE lower(concat(coalesce(p.firstName, ''), ' ', coalesce(p.lastName, '')))
          LIKE lower(concat('%', :q, '%'))
    ORDER BY p.lastName, p.firstName
  """)
    List<Person> simpleSearch(@Param("q") String q, Pageable pageable);


    // NEW: trigram search using the generated column + index (native SQL)
    @Query(value = """
      SELECT p.*
      FROM name_pair p
      WHERE similarity(p.full_name_gen, :q) > :sim
      ORDER BY similarity(p.full_name_gen, :q) DESC
      LIMIT :limit
      """, nativeQuery = true)
    List<Person> trigramSearch(@Param("q") String q,
                               @Param("sim") double similarityThreshold,
                               @Param("limit") int limit);
}
