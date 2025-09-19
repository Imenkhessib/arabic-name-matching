// src/app/core/layout/shell/shell.ts
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterOutlet } from '@angular/router';
import {   Error occurs in the template of component HeaderComponent.

    src/app/core/layout/header/header.ts:6:15:
      6 │   templateUrl: './header.html',
        ╵                ~~~~~~~~~~~~~~~


X [ERROR] TS2305: Module '"../header/header"' has no exported member 'Header'. [plugin angular-compiler]

    src/app/core/layout/shell/shell.ts:5:9:
      5 │ import { Header } from '../header/header';
        ╵          ~~~~~~

 } from '../header/header';
import { Sidebar } from '../sidebar/sidebar';

@Component({
  selector: 'app-shell',
  standalone: true,
  imports: [CommonModule, RouterOutlet, Header, Sidebar],
  templateUrl: './shell.html',
  styleUrls: ['./shell.scss']
})
export class Shell {}
