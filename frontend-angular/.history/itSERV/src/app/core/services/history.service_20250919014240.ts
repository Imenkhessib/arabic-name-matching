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
  // stub data — replace with HTTP later
  list(limit = 20): Observable<HistoryItem[]> {
    return of([
      { inputName: 'imen ben ali', matchedName: 'إيمان بن علي', errorType: 'Translit', score: 92 },
      { inputName: 'احمد', matchedName: 'أحمد', errorType: 'Typo', score: 88 },
      { inputName: 'hala', matchedName: 'هالة', errorType: 'Translit', score: 90 },
    ].slice(0, limit));
  }
}
