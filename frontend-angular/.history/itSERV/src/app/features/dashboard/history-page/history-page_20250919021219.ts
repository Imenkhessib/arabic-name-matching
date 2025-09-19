// src/app/features/dashboard/history-page/history-page.ts
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HistoryService, HistoryItem } from '../../../core/services/history.service';

@Component({
  selector: 'app-history-page',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './history-page.html',
  styleUrls: ['./history-page.scss'],
})
export class HistoryPage implements OnInit {
  rows: HistoryItem[] = [];
  loading = true;

  constructor(private api: HistoryService) {}

  ngOnInit(): void {
    this.api.list(20).subscribe((items: HistoryItem[]) => {
      this.rows = items;
      this.loading = false;
    });
  }

  // <-- This fixes the error
  badgeClass(t: HistoryItem['errorType']): string {
    switch (t) {
      case 'OCR':       return 'badge ocr';
      case 'Typo':      return 'badge typo';
      case 'Translit':  return 'badge translit';
      case 'None':
      default:          return 'badge none';
    }
  }
}
