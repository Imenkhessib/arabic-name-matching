import { CommonModule } from '@angular/common';
import { Component, Input, computed, signal } from '@angular/core';

@Component({
  selector: 'app-circular-stat',
  standalone: true,
  templateUrl: './circular-stat.html',
  styleUrls: ['./circular-stat.scss']
})
export class CircularStat implements OnInit {
  @Input() value: number = 0;   // <- use number, not string
  @Input() label = '';
  @Input() size = 180;
  @Input() arcColor = '#4f46e5';
  @Input() arcWidth = 6;
  @Input() percent = 0;
  @Input() valueFontSize = 32;
  @Input() labelFontSize = 12;
  @Input() valueColor = '#fff';
  @Input() labelColor = '#fff';

  displayValue: number = 0;

  ngOnInit(): void {
    this.animateValue(0, this.value, 1000);  // animate over 1s
  }

  private animateValue(start: number, end: number, duration: number) {
    const range = end - start;
    const stepTime = Math.max(Math.floor(duration / range), 20);
    let current = start;

    const timer = setInterval(() => {
      current += 1;
      this.displayValue = current;
      if (current >= end) {
        this.displayValue = end;
        clearInterval(timer);
      }
    }, stepTime);
  }
}

export class CircularStat {
  /* Card look */
  @Input() title = '';
  @Input() cardWidth = 278;
  @Input() cardBg = '#FAFAFA';
  @Input() cardPadding = 12;
  @Input() cardRadius = 12;

  /* Disc */
  @Input() size = 180;
  @Input() color = '#4f46e5';
  @Input() label = '';
  /** If number → counts up; if string → shown as-is (no count) */
  @Input() value: number | string = '';
  @Input() valueFontSize = 32;
  @Input() labelFontSize = 12;
  @Input() valueColor = '#ffffff';
  @Input() labelColor = '#ffffff';

  /* Arc (0..100 target) */
  @Input() percent = 0;
  @Input() arcColor = '#4f46e5';
  @Input() arcWidth = 6;
  @Input() arcGapDeg = 22;
  @Input() arcOffset = 6;
  @Input() showArcTrack = true;
  @Input() arcTrackColor = 'rgba(79,70,229,.22)';

  /* Animation */
  @Input() animate = true;
  @Input() animationMs = 1200;

  // animated state
  private _p = signal(0);                 // animated percent 0..100
  private _val = signal<string>('');      // displayed value

  // expose to template
  get displayValue(): string { return this._val(); }

  /* Geometry */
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

  ngOnInit() { this.runAnimation(); }
  ngOnChanges() { this.runAnimation(); }

  private runAnimation() {
    const targetP = clamp(+this.percent || 0, 0, 100);
    const isNumeric = typeof this.value === 'number';
    const valueTarget = isNumeric ? Number(this.value) : (this.value ?? '');

    if (!this.animate) {
      this._p.set(targetP);
      this._val.set(isNumeric ? formatInt(valueTarget as number) : String(valueTarget));
      return;
    }

    const start = performance.now();
    const duration = Math.max(200, this.animationMs);
    this._p.set(0);
    this._val.set(isNumeric ? '0' : '');

    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      const e = easeOutCubic(t);

      this._p.set(targetP * e);

      if (isNumeric) {
        this._val.set(formatInt(Math.round((valueTarget as number) * e)));
      } else if (t === 1) {
        this._val.set(String(valueTarget));
      }

      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}

/* helpers */
function easeOutCubic(x: number) { return 1 - Math.pow(1 - x, 3); }
function clamp(n: number, a: number, b: number) { return Math.max(a, Math.min(b, n)); }
function formatInt(n: number) { try { return n.toLocaleString(); } catch { return String(n); } }
