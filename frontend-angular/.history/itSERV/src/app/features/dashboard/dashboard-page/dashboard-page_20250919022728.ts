// src/app/features/dashboard/dashboard-page/dashboard-page.ts
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CircularStat } from '../../../shared/ui/circular-stat/circular-stat'; // ← correct path

@Component({
  selector: 'app-dashboard-page',
  standalone: true,
  imports: [CommonModule, CircularStat],   // ← now it resolves
  templateUrl: './dashboard-page.html',
  styleUrls: ['./dashboard-page.scss'],
})
export class DashboardPage {}
