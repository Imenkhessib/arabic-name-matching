import { Routes } from '@angular/router';
import { Shell } from './core/layout/shell/shell';
import { DashboardPage } from './features/dashboard/dashboard-page/dashboard-page';

export const routes: Routes = [
  { path: '', redirectTo: 'dashboard', pathMatch: 'full' },

  // top-level aliases (old links)
  { path: 'recherche', redirectTo: 'dashboard/search', pathMatch: 'full' },
  { path: 'historique', redirectTo: 'dashboard/history', pathMatch: 'full' },

  {
    path: 'dashboard',
    component: Shell, // Shell wraps header + sidebar
    children: [
      { path: '', component: DashboardPage, title: 'Dashboard' },

      {
        path: 'search',
        loadComponent: () =>
          import('./features/dashboard/search-page/search-page').then(m => m.SearchPage),
        title: 'Recherche',
      },
      // child alias (supports /dashboard/recherche)
      { path: 'recherche', redirectTo: 'search', pathMatch: 'full' },

      {
        path: 'history',
        loadComponent: () =>
          import('./features/dashboard/history-page/history-page').then(m => m.HistoryPage),
        title: 'Historique',
      },
      { path: 'historique', redirectTo: 'history', pathMatch: 'full' },
    ]
  },

  { path: '**', redirectTo: 'dashboard' }
];
