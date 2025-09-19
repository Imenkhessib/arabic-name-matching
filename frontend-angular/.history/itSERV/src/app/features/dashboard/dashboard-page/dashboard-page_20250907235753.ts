import { Component } from '@angular/core';
import { CircularStat } from '../../../shared/ui/circular-stat/circular-stat';
import { StatCard } from '../../../shared/models/stat-card.model';

@Component({
  selector: 'app-dashboard-page',
  imports: [CircularStat],
  templateUrl: './dashboard-page.html',
  styleUrl: './dashboard-page.scss',
})
export class DashboardPage {
  statCards: StatCard[] = [
    {
      title: 'Total des correspondances',
      cardWidth: 278,
      cardBg: '#FAFAFA',
      size: 180,
      color: '#F99C30',
      percent: 100,
      arcWidth: 2,
      arcGapDeg: 100,
      arcOffset: 8,
      arcColor: '#F99C30',
      showArcTrack: false,
      value: '500',
      label: 'Correspondances',
      valueFontSize: 40,
      labelFontSize: 14,
    },
    {
      title: 'Taux de Précision',
      cardWidth: 278,
      cardBg: '#FAFAFA',
      size: 180,
      color: '#4C67FF',
      percent: 100,
      arcWidth: 2,
      arcGapDeg: 100,
      arcOffset: 8,
      arcColor: '#4C67FF',
      showArcTrack: false,
      value: '85%',
      label: 'Précision',
      valueFontSize: 40,
      labelFontSize: 14,
    },
    {
      title: 'Correspondances approuvées',
      cardWidth: 278,
      cardBg: '#FAFAFA',
      size: 180,
      color: '#76D3AB',
      percent: 100,
      arcWidth: 2,
      arcGapDeg: 100,
      arcOffset: 8,
      arcColor: '#76D3AB',
      showArcTrack: false,
      value: '85%',
      label: 'Correctes',
      valueFontSize: 40,
      labelFontSize: 14,
    },
  ];
}
