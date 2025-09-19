// src/app/features/dashboard/history-page/history-page.ts
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HistoryService, HistoryItem } from '../../../core/services/history.service';

@Component({
  selector: 'app-history-page',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dashboard-page.html',   // ← not history-page.html
  styleUrls: ['./dashboard-page.scss'],
  providers: [HistoryService],        // ← ensure DI token is a value (not tree-shaken)
})
export class HistoryPage implements OnInit {

  }

  badgeClass(t: string): string {
    switch (t) {
      case 'OCR': return 'badge ocr';
      case 'Typo': return 'badge typo';
      case 'Translit': return 'badge translit';
      default: return 'badge none';
    }
  }
}
