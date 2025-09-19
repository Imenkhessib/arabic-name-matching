import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs/operators';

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

  constructor(private router: Router) {
    this.router.events
      .pipe(filter(e => e instanceof NavigationEnd))
      .subscribe(() => {
        const url = this.router.url || '';

        if (url.includes('recherche')) {
          this.pageTitle = 'Recherche de nom';
          this.pageIcon = 'assets/icons/search.svg';
          this.showFlags = true;
        } else if (url.includes('historique')) {
          this.pageTitle = 'Historique';
          this.pageIcon = 'assets/icons/history.svg';
          this.showFlags = false;
        } else {
          this.pageTitle = 'Dashboard';
          this.pageIcon = 'assets/icons/dashboard.svg';
          this.showFlags = false;
        }
      });
  }
}
