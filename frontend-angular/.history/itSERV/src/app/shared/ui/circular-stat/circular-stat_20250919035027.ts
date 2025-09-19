import { Component, Input, OnInit } from '@angular/core';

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
