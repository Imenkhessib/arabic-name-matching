import { Component, OnDestroy, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import {
  FormBuilder,
  ReactiveFormsModule,
  FormControl,
  FormGroup
} from '@angular/forms';

import { Subject, of } from 'rxjs';
import {
  debounceTime,
  distinctUntilChanged,
  switchMap,
  takeUntil,
  startWith,
  map,
  tap,
  catchError
} from 'rxjs/operators';

import { SearchService, SearchItem } from '../../../core/services/search.service';

type SearchForm = {
  q: FormControl<string>;
  translit: FormControl<boolean>;
};

@Component({
  selector: 'app-search-page',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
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

  // 👇 preview state for transliteration UX
  preview: string | null = null;
  previewLoading = false;

  private destroy$ = new Subject<void>();

  constructor() {
    /** Stream 1: run the main search */
    this.form.valueChanges
      .pipe(
        startWith(this.form.getRawValue()),
        debounceTime(250),
        distinctUntilChanged((a, b) => a.q === b.q && a.translit === b.translit),
        switchMap(({ q, translit }) => {
          this.loading = true;
          return this.search.query(q ?? '', !!translit);
        }),
        takeUntil(this.destroy$)
      )
      .subscribe(items => {
        this.results = items;
        this.loading = false;
      });

    /** Stream 2: live transliteration preview (when toggle ON + Latin text) */
    this.form.valueChanges
      .pipe(
        startWith(this.form.getRawValue()),
        debounceTime(200),
        map(v => ({ text: v.q ?? '', translit: !!v.translit })),
        distinctUntilChanged((a, b) => a.text === b.text && a.translit === b.translit),
        switchMap(({ text, translit }) => {
          const looksLatin = /[A-Za-zÀ-ÖØ-öø-ÿ]/.test(text);
          if (!translit || !text.trim() || !looksLatin) {
            this.preview = null;
            return of(null);
          }
          this.previewLoading = true;
          return this.search.transliterate(text.trim()).pipe(
            catchError(() => {
              this.previewLoading = false;
              return of(null);
            })
          );
        }),
        takeUntil(this.destroy$)
      )
      .subscribe(res => {
        this.previewLoading = false;
        this.preview = res?.arabic_name?.trim() ? res.arabic_name : null;
      });
  }

  /** Apply the preview value into the input */
  usePreview(): void {
    if (this.preview) {
      this.form.patchValue({ q: this.preview });
      this.preview = null; // hide after applying
    }
  }

onSearch(): void {
  const { q, translit } = this.form.getRawValue();
  console.log('[Search] submit', { q, translit });   // <— add this
  this.loading = true;

  this.search.query(q ?? '', !!translit).pipe(
    tap(items => console.log('[Search] API returned', items)),
    catchError(err => {
      console.error('[Search] HTTP error /api/search:', err);
      this.loading = false;
      return of([] as SearchItem[]);
    })
  ).subscribe(items => {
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

  approve(item: SearchItem): void {
    console.log('Approved:', item);
    // TODO: call your backend to save approval
  }
}
