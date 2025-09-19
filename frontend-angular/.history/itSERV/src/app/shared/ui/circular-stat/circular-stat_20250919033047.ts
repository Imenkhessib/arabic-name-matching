// src/app/shared/ui/circular-stat/circular-stat.ts
import { CommonModule } from '@angular/common';
import { Component, Input, computed, signal } from '@angular/core';

@Component({
  selector: 'app-circular-stat',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './circular-stat.html',
  styleUrls: ['./circular-stat.scss'],
})
export class CircularStat {
  /* Card */
  @Input() title = '';
  @Input() cardWidth = 278;
  @Input() cardBg = '#FAFAFA';
  @Input() cardPadding = 12;
  @Input() cardRadius = 12;

  /* Disc */
  @Input() size = 180;
  @Input() color = '#4f46e5';
  @Input() label = '';
  @Input() value: number | string = '';     // ← accept number or string
  @Input() valueFontSize = 32;
  @Input() labelFontSize = 12;
  @Input() valueColor = '#ffffff';
  @Input() labelColor = '#ffffff';

  /* Arc (progress) */
  @Input() percent = 0;                      // 0..100 (target)
  @Input() arcColor = '#4f46e5';
  @Input() arcWidth = 6;
  @Input() arcGapDeg = 22;
  @Input() arcOffset = 6;
  @Input() showArcTrack = true;
  @Input() arcTrackColor = 'rgba(79,70,229,.22)';

  /* Animation options */
  @Input() animate = true;
  @Input() animationMs = 1200;               // duration

  /** internal animated percent (0..100) */
  private _p = signal(0);
  /** displayed value (count-up if numeric) */
  private _val = signal<string>('');

  // Geometry
  discRadius = computed(() => this.size / 2 - 12);
  arcRadius = computed(() => this.discRadius() + this.arcOffset);
  circumference = computed(() => 2 * Math.PI * this.arcRadius());
  dashArray = computed(() => {
    const gapPx = (this.circumference() * this.arcGapDeg) / 360;
    return `${this.circumference() - gapPx} ${gapPx}`;
  });
  dashOffset = computed(() => {
    const usable = this.circumference() - (this.circumference() * this.arcGapDeg) / 360;
    const filled = (this._p() / 100) * usable;
    const gapPx = (this.circumference() * this.arcGapDeg) / 360;
    return this.circumference() - gapPx - filled;
  });

  /** Expose formatted value */
  get displayValue(): string { return this._val(); }

  ngOnInit() {
    this.runAnimation();
  }

  ngOnChanges() {
    // if inputs change later, re-run animation
    this.runAnimation();
  }

  private runAnimation() {
    const targetP = Math.max(0, Math.min(100, Number(this.percent || 0)));

    // prepare value tween
    const isNumeric = typeof this.value === 'number';
    const valueTarget = isNumeric ? Number(this.value) : this.value;

    if (!this.animate) {
      this._p.set(targetP);
      this._val.set(isNumeric ? this.formatInt(valueTarget as number) : String(valueTarget ?? ''));
      return;
    }

    const start = performance.now();
    const duration = Math.max(200, this.animationMs);

    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      const e = this.easeOutCubic(t);      // smoother than linear

      this._p.set(targetP * e);

      if (isNumeric) {
        this._val.set(this.formatInt(Math.round((valueTarget as number) * e)));
      } else {
        // non numeric: show final text at end
        if (t === 1) this._val.set(String(valueTarget ?? ''));
      }

      if (t < 1) requestAnimationFrame(tick);
    };

    // init values
    this._p.set(0);
    this._val.set(isNumeric ? '0' : '');
    requestAnimationFrame(tick);
  }

  private easeOutCubic(x: number) {
    return 1 - Math.pow(1 - x, 3);
  }

  private formatInt(n: number): string {
    try { return n.toLocaleString(); } catch { return String(n); }
  }
}
