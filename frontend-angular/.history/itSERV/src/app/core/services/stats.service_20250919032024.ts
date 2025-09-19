import { Injectable } from '@angular/core';
import { Observable, of } from 'rxjs';

export interface DashboardSummary {
  totalMatches30d: number;        // number
  avgAccuracy: number;            // 0..1 or 0..100? (match your template)
  manualCorrectionsRate: number;  // 0..1 or 0..100? (match your template)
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
