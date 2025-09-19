import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CircularStat } from '../../../shared/ui/circular-stat/circular-stat';
import { StatsService, DashboardSummary } from '../../../core/services/stats.service';

@Component({
  selector: 'app-dashboard-page',
  standalone: true,
  imports: [CommonModule, CircularStat],
  templateUrl: './dashboard-page.html',
  styleUrls: ['./dashboard-page.scss']
})
export class DashboardPage implements OnInit {
  summary: DashboardSummary | null = null;

  constructor(private stats: StatsService) {}

  ngOnInit(): void {
    this.stats.getSummary().subscribe(s => this.summary = s);
  }
}
