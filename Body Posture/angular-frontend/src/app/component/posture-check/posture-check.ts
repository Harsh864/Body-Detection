import { Component, ViewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { BaseChartDirective } from 'ng2-charts';
import { ChartConfiguration, ChartOptions, ChartType } from 'chart.js';
import { HttpClientModule } from '@angular/common/http';
import { Chart, registerables } from 'chart.js';
Chart.register(...registerables);

// Define an interface for the API response to ensure type safety.
interface PostureAnalysisResult {
  // Defined based on usage in the template for strong typing
  posture_score: number;
  status: string;
  angle?: number;
  primary_angle?: number;
  head_angle?: number;
  processed_image?: string;
  [key: string]: any;
}

@Component({
  selector: 'app-posture-check',
  standalone: true,
  imports: [CommonModule, BaseChartDirective, HttpClientModule],
  templateUrl: './posture-check.html',
  styleUrls: ['./posture-check.css']
})
export class PostureCheckComponent {
  selectedFile: File | null = null;
  imagePreview: string | ArrayBuffer | null = null;
  result: PostureAnalysisResult | null = null;
  errorMsg: string = '';
  isLoading: boolean = false;

  showDonut = true; // toggle between donut & pie

  animatedScore = 0;

  animateScore(target: number) {
    this.animatedScore = 0;
    const step = target / 60; // smooth animation over ~1 sec
    const interval = setInterval(() => {
      if (this.animatedScore < target) {
        this.animatedScore += step;
      } else {
        this.animatedScore = target;
        clearInterval(interval);
      }
    }, 16);
  }

  @ViewChild(BaseChartDirective) chart?: BaseChartDirective;

  // Chart Data
  public activityChartData: ChartConfiguration['data'] = {
    labels: ['Work', 'Rest', 'Break'],
    datasets: [
      {
        data: [60, 25, 15],
        backgroundColor: ['#4a90e2', '#28a745', '#ffc107'],
        hoverOffset: 10
      }
    ]
  };

  // Define separate options for each chart type
  public doughnutChartOptions: ChartConfiguration<'doughnut'>['options'] = {
    responsive: true,
    cutout: '70%',
    plugins: {
      legend: { position: 'bottom', labels: { color: '#333', font: { size: 14 } } },
      tooltip: { enabled: true }
    }
  };

  public pieChartOptions: ChartConfiguration<'pie'>['options'] = {
    responsive: true,
    plugins: {
      legend: { position: 'bottom', labels: { color: '#333', font: { size: 14 } } },
      tooltip: { enabled: true }
    }
  };

  // Properties to bind to the chart in the template
activityChartType: ChartType = 'doughnut';
activityChartOptions: ChartOptions;

constructor(private http: HttpClient) {
  this.activityChartOptions = (this.doughnutChartOptions || {}) as ChartOptions;
}

  // File selection - with improved type safety
  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    if (file) this.handleFile(file);
  };

  onFileDrop(event: DragEvent) {
    event.preventDefault();
    const file = event.dataTransfer?.files?.[0];
    if (file) this.handleFile(file);
  }

  handleFile(file: File) {
    this.selectedFile = file;
    this.result = null;
    this.errorMsg = '';

    const reader = new FileReader();
    reader.onload = () => (this.imagePreview = reader.result);
    reader.readAsDataURL(file);
  }

  // Upload and analyze
  onUpload() {
    if (!this.selectedFile) {
      this.errorMsg = 'Please select an image first.';
      return;
    }

    this.isLoading = true;
    this.result = null;
    this.errorMsg = '';

    const formData = new FormData();
    formData.append('image', this.selectedFile);

    const apiUrl = 'http://localhost:8090/accept-image/analyze';

    this.http.post<PostureAnalysisResult>(apiUrl, formData).subscribe({
      next: (response) => {
        this.result = response;
        this.isLoading = false;

        // Update chart dynamically (example)
        const work = Math.floor(Math.random() * 40) + 50;
        const rest = Math.floor(Math.random() * 20) + 5;
        const breakTime = 100 - (work + rest);

        this.updateChartData(work, rest, breakTime);
        this.animateScore(this.result.posture_score);
      },
      error: (err: HttpErrorResponse) => {
        console.error(err);
        this.errorMsg = err.error?.error || 'Error analyzing posture.';
        this.isLoading = false;
      }
    });
  }

  updateChartData(work: number, rest: number, breakTime: number) {
    this.activityChartData.datasets[0].data = [work, rest, breakTime];
    this.chart?.update();
  }

  clearSelection() {
    this.selectedFile = null;
    this.imagePreview = null;
    this.result = null;
    this.errorMsg = '';
  }

  // Toggle donut ↔ pie
  toggleChartType() {
  this.showDonut = !this.showDonut;
  this.activityChartType = this.showDonut ? 'doughnut' : 'pie';
  this.activityChartOptions = this.showDonut
    ? (this.doughnutChartOptions || {}) as ChartOptions
    : (this.pieChartOptions || {}) as ChartOptions;
}
}
