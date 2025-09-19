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
import { SearchService, SearchItem } from '../../../core/services/search.service'
import { of } from 'rxjs';
import { catchError, tap } from 'rxjs/operators';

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
          return this.search.transliterate(text.trim());
        }),
        takeUntil(this.destroy$)
      )
      .subscribe(res => {
        this.previewLoading = false;
        this.preview = res?.arabic_name?.trim() ? res.arabic_name : null;
      });
  }
    usePreview() {
        if (this.preview) {
          this.form.patchValue({ q: this.preview });
          this.preview = null; // hide after applying
    }
  }

  }

  
  onSearch(): void {
    const { q, translit } = this.form.getRawValue();
    this.loading = true;

    this.search.query(q ?? '', !!translit).pipe(
      tap(items => console.log('API returned:', items)),
      catchError(err => {
        console.error('HTTP error /api/search:', err);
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


  approve(item: SearchItem) {
  console.log('Approved:', item);
  // TODO: call your backend to save approval
}

}
