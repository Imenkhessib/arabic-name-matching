// src/app/core/services/history.service.ts
import { Injectable } from '@angular/core';
import { Observable, of } from 'rxjs';

export interface HistoryItem {
  inputName: string;
  matchedName: string;
  errorType: 'OCR' | 'Typo' | 'Translit' | 'None';
  score: number; // 0-100
  when?: string;
}

@Injectable({ providedIn: 'root' })
export class HistoryService {
  list(limit = 20): Observable<HistoryItem[]> {
    const data = [
      { inputName: 'imen ben ali', matchedName: 'إيمان بن علي', errorType: 'Translit' as const, score: 92 },
      { inputName: 'احمد',        matchedName: 'أحمد',         errorType: 'Typo'     as const, score: 88 },
      { inputName: 'hala',         matchedName: 'هالة',         errorType: 'Translit' as const, score: 90 },
      { inputName: 'foo',          matchedName: '—',            errorType: 'None'     as const, score: 60 },
    ] satisfies HistoryItem[];

    return of(data.slice(0, limit));
  }
}
