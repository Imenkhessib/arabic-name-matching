import { Injectable } from '@angular/core';
import { Observable, of } from 'rxjs';

export interface DashboardSummary {
  totalMatches30d: number;        // e.g., 1248
  precisionRate: number;          // 0..100
  manualCorrectionsRate: number;  // 0..100
  avgAccuracy: number;
  progress30d?: number;           // optional, for arc progress of 1st card
}

@Injectable({ providedIn: 'root' })
export class StatsService {
  // Replace with HttpClient call later
  getSummary(): Observable<DashboardSummary> {
    return of({
      totalMatches30d: 1248,
      precisionRate: 92,
      manualCorrectionsRate: 38,
      progress30d: 76
    });
  }
}
