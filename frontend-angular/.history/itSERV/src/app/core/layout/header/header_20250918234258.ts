// src/app/core/layout/header/header.ts
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, NavigationEnd, ActivatedRoute } from '@angular/router';
import { filter, map } from 'rxjs/operators';

@Component({
  selector: 'app-header',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './header.html',
  styleUrls: ['./header.scss'],
})
export class Header {
  pageTitle = '';
  pageIcon = '';
  showFlags = false;

  constructor(private router: Router, private route: ActivatedRoute) {
    this.router.events
      .pipe(
        filter(e => e instanceof NavigationEnd),
        map(() => {
          // Walk down to deepest child route
          let r = this.route;
          while (r.firstChild) r = r.firstChild;
          return r;
        }),
        map(r => r.snapshot.data as { headerTitle?: string; headerIcon?: string; showFlags?: boolean })
      )
      .subscribe(data => {
        this.pageTitle = data.headerTitle ?? 'Dashboard';
        this.pageIcon  = data.headerIcon  ?? 'assets/icons/dashboard.svg';
        this.showFlags = !!data.showFlags;
      });
  }
}
