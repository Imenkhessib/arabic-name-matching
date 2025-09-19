// src/app/core/services/stats.service.ts
import { Injectable } from '@angular/core';
import { Observable, of } from 'rxjs';

export interface DashboardSummary {
  totalMatches30d: number;
  avgAccuracy: number;            // ← use this name
  manualCorrectionsRate: number;  // 0..1 (e.g. 0.38)
  progress30d: number;            // optional trend, 0..1 or %
}

@Injectable({ providedIn: 'root' })
export class StatsService {
  getSummary(): Observable<DashboardSummary> {
    // stub data — replace with real HTTP when ready
    return of({
      totalMatches30d: 1248,
      avgAccuracy: 0.92,            // ← provide avgAccuracy (0..1)
      manualCorrectionsRate: 0.38,  // ← 0..1
      progress30d: 0.12,
    });
  }
}
