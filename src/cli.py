from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from src.models import Expense
from src.database import (
    add_expense,
    get_all_expenses,
    delete_expense,
    get_expenses_by_category,
    get_summary,
    search_expenses, # Yeni eklediğimiz fonksiyonu import ettik
)

console = Console()

def print_expenses(expenses: list[Expense]) -> None:
    """Display expenses in a formatted table."""
    if not expenses:
        console.print("[yellow]No expenses found.[/yellow]")
        return

    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("ID", style="dim", width=6)
    table.add_column("Date", width=12)
    table.add_column("Category", width=14)
    table.add_column("Description")
    table.add_column("Amount", justify="right", style="green")

    for expense in expenses:
        table.add_row(
            str(expense.id),
            expense.date,
            expense.category,
            expense.description,
            f"${expense.amount:.2f}",
        )
    console.print(table)

def prompt_add_expense() -> None:
    """Prompt the user to enter a new expense."""
    console.print(Panel("Add New Expense", style="bold green"))
    while True:
        try:
            amount = float(input("  Amount: "))
            if amount <= 0:
                console.print("[red]Amount must be greater than zero.[/red]")
                continue
            break
        except ValueError:
            console.print("[red]Please enter a valid number.[/red]")

    console.print(f"  Categories: {', '.join(Expense.VALID_CATEGORIES)}")
    while True:
        category = input("  Category: ").strip().lower()
        if category in Expense.VALID_CATEGORIES:
            break
        console.print("[red]Invalid category. Please choose from the list.[/red]")

    description = input("  Description: ").strip()
    if not description:
        description = "No description"

    expense = Expense(amount=amount, category=category, description=description)
    new_id = add_expense(expense)
    console.print(f"[green]✓ Expense added with ID {new_id}.[/green]")

def prompt_delete_expense() -> None:
    """Prompt the user to delete an expense by ID."""
    console.print(Panel("Delete Expense", style="bold red"))
    try:
        expense_id = int(input("  Enter expense ID to delete: "))
    except ValueError:
        console.print("[red]Invalid ID.[/red]")
        return

    if delete_expense(expense_id):
        console.print(f"[green]✓ Expense {expense_id} deleted.[/green]")
    else:
        console.print(f"[red]No expense found with ID {expense_id}.[/red]")

def prompt_filter_by_category() -> None:
    """Prompt the user to filter expenses by category."""
    console.print(f"  Categories: {', '.join(Expense.VALID_CATEGORIES)}")
    category = input("  Enter category: ").strip().lower()
    expenses = get_expenses_by_category(category)
    print_expenses(expenses)

def prompt_search_expenses() -> None:
    """Search expenses by keyword in description."""
    keyword = input("  Enter keyword to search: ").strip()
    expenses = search_expenses(keyword)
    print_expenses(expenses)

def show_summary() -> None:
    """Display total spending by category."""
    summary = get_summary()
    if not summary:
        console.print("[yellow]No data yet.[/yellow]")
        return

    table = Table(title="Spending Summary", box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Category", width=16)
    table.add_column("Total", justify="right", style="green")

    total = 0.0
    for category, amount in sorted(summary.items()):
        table.add_row(category, f"${amount:.2f}")
        total += amount

    table.add_section()
    table.add_row("[bold]TOTAL[/bold]", f"[bold]${total:.2f}[/bold]")
    console.print(table)

def run_cli() -> None:
    """Main loop for the CLI application."""
    console.print(Panel.fit("💰 Expense Tracker", style="bold blue"))
    initialize_menu()

def initialize_menu() -> None:
    """Display the main menu and handle user input."""
    from src.database import initialize_database
    initialize_database()

    menu = """
  [1] Add expense
  [2] List all expenses
  [3] Filter by category
  [4] Show summary
  [5] Delete expense
  [6] Search by keyword
  [0] Exit
"""
    while True:
        console.print(Panel(menu.strip(), title="Menu", style="cyan"))
        choice = input("  Your choice: ").strip()

        if choice == "1":
            prompt_add_expense()
        elif choice == "2":
            print_expenses(get_all_expenses())
        elif choice == "3":
            prompt_filter_by_category()
        elif choice == "4":
            show_summary()
        elif choice == "5":
            prompt_delete_expense()
        elif choice == "6":
            prompt_search_expenses()
        elif choice == "0":
            console.print("[bold blue]Goodbye! 👋[/bold blue]")
            break
        else:
            console.print("[red]Invalid choice. Please enter 0-6.[/red]")