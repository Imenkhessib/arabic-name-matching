// src/app/features/dashboard/dashboard-page/dashboard-page.ts
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CircularStat } from '../../../shared/circular-stat/circular-stat'; // adjust path if different

@Component({
  selector: 'app-dashboard-page',
  standalone: true,
  imports: [CommonModule, CircularStat],   // ← add CircularStat here
  templateUrl: './dashboard-page.html',
  styleUrls: ['./dashboard-page.scss']
})
export class DashboardPage {}
