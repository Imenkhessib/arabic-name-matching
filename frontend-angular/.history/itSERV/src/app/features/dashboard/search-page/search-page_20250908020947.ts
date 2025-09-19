import { Component, OnDestroy, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import {
  FormBuilder,
  ReactiveFormsModule,
  FormControl,
  FormGroup
} from '@angular/forms';
import {
  Subject,
  debounceTime,
  distinctUntilChanged,
  switchMap,
  takeUntil,
  startWith
} from 'rxjs';
import { SearchService, SearchItem } from '../../../core/services/search.service';

type SearchForm = {
  q: FormControl<string>;
  translit: FormControl<boolean>;
};

@Component({
  selector: 'app-search-page',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div style="background:#2563eb;color:#fff;padding:.5rem;border-radius:.5rem;margin-bottom:.75rem">
      SearchPage SAFE MODE ✅
    </div>

    <form [formGroup]="form" (ngSubmit)="onSearch()" style="display:flex;gap:.5rem">
      <input type="text"
             [formControl]="form.controls.q"
             placeholder="Ex : محمد جمعة"
             style="flex:1;padding:.6rem;border:1px solid #ddd;border-radius:8px" />
      <button type="submit"
              style="padding:.6rem .9rem;border:none;border-radius:8px;background:#4f46e5;color:#fff">
        Rechercher
      </button>
    </form>

    <div *ngIf="loading" style="margin-top:.5rem;color:#666">Recherche en cours…</div>
    <ul *ngIf="!loading && results.length" style="margin-top:.75rem;padding-left:1rem">
      <li *ngFor="let r of results">{{ r.name }} — {{ r.tag }}</li>
    </ul>
    <div *ngIf="!loading && !results.length" style="margin-top:.5rem;color:#666">Aucun résultat.</div>
  `,
  templateUrl: './search-page.html',
  styleUrls: ['./search-page.scss'],
})
export class SearchPage implements OnDestroy {
  private fb = inject(FormBuilder);
  private search = inject(SearchService);

  form: FormGroup<SearchForm> = this.fb.nonNullable.group({
    q: this.fb.nonNullable.control(''),
    translit: this.fb.nonNullable.control(false),
  });

  results: SearchItem[] = [];
  loading = false;
  private destroy$ = new Subject<void>();

  constructor() {
    this.form.valueChanges
      .pipe(
        startWith(this.form.getRawValue()),
        debounceTime(250),
        distinctUntilChanged((a, b) => a.q === b.q && a.translit === b.translit),
        switchMap(({ q, translit }) => {
          this.loading = true;
          return this.search.query(q ?? '', !!translit);   // ← coalesce + cast
        }),
        takeUntil(this.destroy$)
      )
      .subscribe(items => {
        this.results = items;
        this.loading = false;
      });
  }

  onSearch(): void {
    const { q, translit } = this.form.getRawValue();
    this.loading = true;
    this.search.query(q ?? '', !!translit).subscribe(items => { // ← coalesce + cast
      this.results = items;
      this.loading = false;
    });
  }

  onToggleTranslit(): void {
    const { translit } = this.form.getRawValue();
    console.log('transliteration toggled:', translit);
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }
}
