// src/app/shared/circular-stat/circular-stat.ts
import { CommonModule } from '@angular/common';
import { Component, computed, Input, signal } from '@angular/core';

@Component({
  selector: 'app-circular-stat',
  standalone: true,                     // ← add this
  imports: [CommonModule],
  templateUrl: './circular-stat.html',
  styleUrls: ['./circular-stat.scss'],  // ← plural 'styleUrls'
})
export class CircularStat {
  @Input() title = 'Total des correspondances';

  @Input() cardWidth = 278;
  @Input() cardBg = '#FAFAFA';
  @Input() cardPadding = 12;
  @Input() cardRadius = 12;

  /* Disc */
  @Input() size = 180;
  @Input() color = '#f59e0b';
  @Input() value: string = '';
  @Input() label = '';
  @Input() valueFontSize = 32;          // ← these inputs are fine
  @Input() labelFontSize = 12;
  @Input() valueColor = '#ffffff';
  @Input() labelColor = '#ffffff';

  /* Arc */
  @Input() percent = 85;
  @Input() arcColor = '#f59e0b';
  @Input() arcWidth = 6;
  @Input() arcGapDeg = 22;
  @Input() arcOffset = 6;
  @Input() showArcTrack = false;
  @Input() arcTrackColor = 'rgba(245,158,11,.25)';

  readonly _p = signal(0);
  ngOnChanges() {
    const p = Number(this.percent ?? 0);
    this._p.set(Math.max(0, Math.min(100, p)));
  }

  discRadius = computed(() => this.size / 2 - 12);
  arcRadius = computed(() => this.discRadius() + this.arcOffset);
  circumference = computed(() => 2 * Math.PI * this.arcRadius());

  dashArray = computed(() => {
    const gapPx = (this.circumference() * this.arcGapDeg) / 360;
    return `${this.circumference() - gapPx} ${gapPx}`;
  });

  dashOffset = computed(() => {
    const usable =
      this.circumference() - (this.circumference() * this.arcGapDeg) / 360;
    const filled = (this._p() / 100) * usable;
    const gapPx = (this.circumference() * this.arcGapDeg) / 360;
    return this.circumference() - gapPx - filled;
  });
}
