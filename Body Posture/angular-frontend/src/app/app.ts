import { Component, signal } from '@angular/core';
// import { RouterOutlet } from '@angular/router';
import { PostureCheckComponent } from './component/posture-check/posture-check';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [PostureCheckComponent],
  template: `<app-posture-check></app-posture-check>`,
  styleUrls: []
})
export class App {
}
