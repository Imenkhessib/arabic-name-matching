import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { delay, map } from 'rxjs/operators';

export interface SearchItem {
  id: number;
  name: string;
  tag: string;
}

@Injectable({ providedIn: 'root' })
export class SearchService {
  // Mock for now; swap to HttpClient later
  private mock: SearchItem[] = [
    { id: 1, name: 'محمد جمعة', tag: 'person' },
    { id: 2, name: 'جمعة محمد', tag: 'person' },
    { id: 3, name: 'Ahmed Jomaa', tag: 'latin' },
  ];

  constructor(private http: HttpClient) {}

  query(q: string, translit: boolean): Observable<SearchItem[]> {
    const s = (q ?? '').trim().toLowerCase();
    return of(this.mock).pipe(
      delay(250),
      map(list =>
        !s
          ? list
          : list.filter(x =>
              x.name.toLowerCase().includes(s) ||
              this.normalize(x.name).includes(this.normalize(s))
            )
      )
    );
  }

  private normalize(v: string): string {
    return v
      .normalize('NFKD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/\s+/g, ' ')
      .trim()
      .toLowerCase();
  }
}
