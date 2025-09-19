import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { catchError } from 'rxjs/operators';

export interface HistoryItem {
  id: number;
  inputName: string;
  matchedName: string;
  errorType: 'OCR' | 'Typo' | 'Translit' | 'None' | string;
  score: number;      // 0..100
  createdAt: string;  // ISO
}

@Injectable({ providedIn: 'root' })
export class HistoryService {
  private baseUrl = 'http://localhost:8080/api';

  constructor(private http: HttpClient) {}

  list(limit = 20): Observable<HistoryItem[]> {
    const params = new HttpParams().set('limit', limit);
    return this.http.get<HistoryItem[]>(`${this.baseUrl}/history`, { params }).pipe(
      // Mock fallback so the UI shows even without backend
      catchError(() =>
        of<HistoryItem[]>([
          { id: 1, inputName: 'خديجة بنت أحمد', matchedName: 'خديجة بنت أحمد', errorType: 'None', score: 92, createdAt: new Date().toISOString() },
          { id: 2, inputName: 'Mohamed Ben Ali Tounsi', matchedName: 'محمد بن علي تونسي', errorType: 'Translit', score: 90, createdAt: new Date().toISOString() },
          { id: 3, inputName: 'فاطمة بنت خالد', matchedName: 'فاطمة بنت خالد', errorType: 'None', score: 93, createdAt: new Date().toISOString() },
          { id: 4, inputName: 'قاسم بن رشيد', matchedName: 'قاسم بن رشيد', errorType: 'None', score: 85, createdAt: new Date().toISOString() },
          { id: 5, inputName: 'حسان طارڤالسي', matchedName: 'حسان طارڤالسي', errorType: 'OCR', score: 77, createdAt: new Date().toISOString() },
          { id: 6, inputName: 'أمينة عبد ابراهيم', matchedName: 'أمينة عبد إبراهيم', errorType: 'Typo', score: 71, createdAt: new Date().toISOString() },
          { id: 7, inputName: 'khalil tba Rachid', matchedName: 'خليل بن رشيد', errorType: 'Translit', score: 58, createdAt: new Date().toISOString() },
          { id: 8, inputName: 'سنية بنت عمر', matchedName: 'سنية بنت عمر', errorType: 'None', score: 80, createdAt: new Date().toISOString() },
        ])
      )
    );
  }
}
