import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface SearchItem {
  id: number;
  name: string;
  tag: string;
  score?: number;   // <-- add this
}

export interface TransliterateResponse {
  latin_name: string;
  arabic_name: string;
}

@Injectable({ providedIn: 'root' })
export class SearchService {
  private baseUrl = 'http://localhost:8080/api'; // Spring Boot backend

  constructor(private http: HttpClient) {}

  query(q: string, translit: boolean): Observable<SearchItem[]> {
    const params = new HttpParams()
      .set('q', q ?? '')
      .set('translit', String(!!translit));

    return this.http.get<SearchItem[]>(`${this.baseUrl}/search`, { params });
  }

  transliterate(name: string): Observable<TransliterateResponse> {
    const params = new HttpParams().set('name', name ?? '');
    return this.http.get<TransliterateResponse>(`${this.baseUrl}/transliterate`, { params });
  }
}

