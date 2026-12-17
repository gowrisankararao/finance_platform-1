import { HttpClient } from '@angular/common/http';
import {
  ChangeDetectorRef,
  Component,
  OnInit,
  inject
} from '@angular/core';
import { forkJoin } from 'rxjs';

interface Expense {
  transaction_id: string;
  date: string;
  department: string;
  category: string;
  description: string;
  amount: number;
  currency: string;
  status: string;
}

interface ExpenseResponse {
  count: number;
  items: Expense[];
}

interface FinanceSummary {
  currency: string;
  transaction_count: number;
  total_spend: number;
  by_department: Record<string, number>;
  by_category: Record<string, number>;
  data_note: string;
}

interface BudgetDepartment {
  department: string;
  budget: number;
  actual: number;
  variance: number;
  utilization_pct: number;
  status: string;
  currency: string;
}

interface BudgetSummary {
  month: string;
  departments: BudgetDepartment[];
  data_note: string;
}
interface MonthlySpending {
  month: string;
  currency: string;
  total_spending: number;
}

interface MonthlySpendingResponse {
  count: number;
  items: MonthlySpending[];
}

@Component({
  selector: 'app-root',
  standalone: true,
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit {
  private readonly http = inject(HttpClient);
  private readonly changeDetector = inject(ChangeDetectorRef);

  summary: FinanceSummary | null = null;
  expenses: Expense[] = [];
  budgetSummary: BudgetSummary | null = null;
  monthlySpending: MonthlySpending[] = [];
  selectedMonth = '2026-10';
  loading = true;
  error = '';

  ngOnInit(): void {
    this.refresh();
  }

  refresh(): void {
    this.loading = true;
    this.error = '';
forkJoin({
  summary: this.http.get<FinanceSummary>('/api/v1/summary'),
  expenses: this.http.get<ExpenseResponse>('/api/v1/expenses'),
  budget: this.http.get<BudgetSummary>(
    `/api/v1/budgets?month=${this.selectedMonth}`
  ),
  monthlyReport: this.http.get<MonthlySpendingResponse>(
    '/api/v1/reports/monthly-spending'
  )
}).subscribe({
  next: (result) => {
    this.summary = result.summary;
    this.expenses = result.expenses.items;
    this.budgetSummary = result.budget;
    this.monthlySpending = result.monthlyReport.items;
    this.loading = false;
    this.changeDetector.markForCheck();
  },
  error: () => {
    this.error =
      'Could not load finance data. Check that the API and gateway are running.';
    this.loading = false;
    this.changeDetector.markForCheck();
  }
});
  }

  onMonthChange(event: Event): void {
    const select = event.target as HTMLSelectElement;
    this.selectedMonth = select.value;
    this.refresh();
  }

  get departments(): { name: string; amount: number }[] {
    return Object.entries(this.summary?.by_department ?? {})
      .map(([name, amount]) => ({ name, amount }))
      .sort((a, b) => b.amount - a.amount);
  }

  get recentExpenses(): Expense[] {
    return this.expenses.slice(0, 7);
  }

  get pendingCount(): number {
    return this.expenses.filter((expense) => expense.status === 'pending').length;
  }

  get totalBudget(): number {
    return (
      this.budgetSummary?.departments.reduce(
        (sum, item) => sum + item.budget,
        0
      ) ?? 0
    );
  }

  get budgetActual(): number {
    return (
      this.budgetSummary?.departments.reduce(
        (sum, item) => sum + item.actual,
        0
      ) ?? 0
    );
  }

  get budgetVariance(): number {
    return this.budgetActual - this.totalBudget;
  }

  barWidth(amount: number): number {
    const largest = Math.max(...this.departments.map((item) => item.amount), 1);
    return Math.max(4, Math.round((amount / largest) * 100));
  }

  budgetWidth(item: BudgetDepartment): number {
    if (item.budget <= 0) {
      return 0;
    }

    return Math.min(100, (item.actual / item.budget) * 100);
  }

  money(amount: number): string {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: this.summary?.currency ?? 'USD'
    }).format(amount);
  }
}