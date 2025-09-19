import { Component } from '@angular/core';
import { Router } from '@angular/router';

@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
  styleUrls: ['./header.component.scss']
})
export class HeaderComponent {
  pageTitle = '';
  pageIcon = '';
  showFlags = false;

  constructor(private router: Router) {
    this.router.events.subscribe(() => {
      const url = this.router.url;
      if (url.includes('dashboard')) {
        this.pageTitle = 'Dashboard';
        this.pageIcon = 'assets/icons/dashboard.svg';
        this.showFlags = false;
      } else if (url.includes('recherche')) {
        this.pageTitle = 'Recherche de nom';
        this.pageIcon = 'assets/icons/search.svg';
        this.showFlags = true;
      } else if (url.includes('historique')) {
        this.pageTitle = 'Historique';
        this.pageIcon = 'assets/icons/history.svg';
        this.showFlags = false;
      }
    });
  }
}
