import { CommonModule } from '@angular/common';
import { Component, computed, Input, signal } from '@angular/core';

@Component({
  selector: 'app-circular-stat',
  imports: [CommonModule],
  templateUrl: './circular-stat.html',
  styleUrl: './circular-stat.scss',
})
export class CircularStat {
  @Input() title = 'Total des correspondances';

  @Input() cardWidth = 278; // px
  @Input() cardBg = '#FAFAFA'; // card background
  @Input() cardPadding = 12; // px
  @Input() cardRadius = 12; // px

  /* Disc */
  @Input() size = 180; // overall size (px)
  @Input() color = '#f59e0b'; // disc fill
  @Input() value: string = ''; // center value
  @Input() label = ''; // center label
  @Input() valueFontSize = 32;
  @Input() labelFontSize = 12;
  @Input() valueColor = '#ffffff';
  @Input() labelColor = '#ffffff';

  /* Arc (progress) */
  @Input() percent = 85; // 0..100
  @Input() arcColor = '#f59e0b'; // arc stroke color
  @Input() arcWidth = 6; // arc stroke width
  @Input() arcGapDeg = 22; // visual gap in degrees
  @Input() arcOffset = 6; // distance of arc outside the disc (px)
  @Input() showArcTrack = false; // faint background track
  @Input() arcTrackColor = 'rgba(245,158,11,.25)';

  /* Signals / computed geometry */
  readonly _p = signal(0);
  ngOnChanges() {
    // clamp percent whenever it changes
    const p = Number(this.percent ?? 0);
    this._p.set(Math.max(0, Math.min(100, p)));
  }

  discRadius = computed(() => this.size / 2 - 12); // inner disc padding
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
