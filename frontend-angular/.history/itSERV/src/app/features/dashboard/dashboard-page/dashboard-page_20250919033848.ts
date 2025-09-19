// src/app/features/dashboard/dashboard-page/dashboard-page.ts
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CircularStat } from '../../../shared/ui/circular-stat/circular-stat';
import { StatsService, DashboardSummary } from '../../../core/services/stats.service';

type StatCard = {
  title: string;
  cardWidth: number;
  cardBg: string;
  size: number;
  color: string;
  percent: number;
  arcWidth: number;
  arcGapDeg: number;
  arcOffset: number;
  arcColor: string;
  showArcTrack: boolean;
  value: string;
  label: string;
  valueFontSize: number;
  labelFontSize: number;
};

@Component({
  selector: 'app-dashboard-page',
  standalone: true,
  imports: [CommonModule, CircularStat],
  templateUrl: './dashboard-page.html',
  styleUrls: ['./dashboard-page.scss']
})
export class DashboardPage implements OnInit {
  summary: DashboardSummary | null = null;

  // sample data for the three circular cards
  statCards: StatCard[] = [
    {
      title: 'Total correspondances',
      cardWidth: 278,
      cardBg: '#FAFAFA',
      size: 180,
      color: '#4f46e5',
      percent: 86,
      arcWidth: 6,
      arcGapDeg: 22,
      arcOffset: 6,
      arcColor: '#4f46e5',
      showArcTrack: true,
      value: '1 248',
      label: 'depuis 30j',
      valueFontSize: 32,
      labelFontSize: 12,
    },
    {
      title: 'Taux de précision',
      cardWidth: 278,
      cardBg: '#FAFAFA',
      size: 180,
      color: '#10b981',
      percent: 92,
      arcWidth: 6,
      arcGapDeg: 22,
      arcOffset: 6,
      arcColor: '#10b981',
      showArcTrack: true,
      value: '92%',
      label: 'moyenne',
      valueFontSize: 32,
      labelFontSize: 12,
    },
    {
      title: 'Corrections manuelles',
      cardWidth: 278,
      cardBg: '#FAFAFA',
      size: 180,
      color: '#f59e0b',
      percent: 38,
      arcWidth: 6,
      arcGapDeg: 22,
      arcOffset: 6,
      arcColor: '#f59e0b',
      showArcTrack: true,
      value: '38%',
      label: 'des cas',
      valueFontSize: 32,
      labelFontSize: 12,
    },
  ];

  constructor(private stats: StatsService) {}

  ngOnInit(): void {
    this.stats.getSummary().subscribe(s => this.summary = s);
  }
}

export class DashboardPage {
  Math = Math;
   