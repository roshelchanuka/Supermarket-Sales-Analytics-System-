import os
import pytest
from datetime import datetime
import app  # your system code filename without .py

# Test file names to isolate tests
TEST_USER_FILE = "test_users.csv"
TEST_BRANCHES_FILE = "test_branches.csv"
TEST_PRODUCTS_FILE = "test_products.csv"
TEST_SALES_FILE = "test_sales.csv"

def clear_test_files():
    for f in [TEST_USER_FILE, TEST_BRANCHES_FILE, TEST_PRODUCTS_FILE, TEST_SALES_FILE]:
        if os.path.exists(f):
            os.remove(f)

def initialize_test_files():
    # Create test CSV files with sample data
    app.save_data(TEST_USER_FILE, [['testuser', 'testpass']], headers=['Username', 'Password'])
    app.save_data(TEST_BRANCHES_FILE, [['4', 'Branch A', 'Location A']], headers=['Branch ID', 'Branch Name', 'Location'])
    app.save_data(TEST_PRODUCTS_FILE, [['4', 'Product A']], headers=['Product ID', 'Product Name'])
    app.save_data(
        TEST_SALES_FILE,
        [['4', '4', '240', datetime.now().strftime('%m/%d/%Y')]],
        headers=['Branch ID', 'Product ID', 'Amount Sold', 'Date']
    )

@pytest.fixture(scope="module", autouse=True)
def setup_and_teardown():
    clear_test_files()
    initialize_test_files()
    yield
    clear_test_files()

@pytest.fixture(autouse=True)
def patch_file_constants(monkeypatch):
    # Patch file constants so system code reads test CSVs
    monkeypatch.setattr(app, 'USER_FILE', TEST_USER_FILE)
    monkeypatch.setattr(app, 'BRANCHES_FILE', TEST_BRANCHES_FILE)
    monkeypatch.setattr(app, 'PRODUCTS_FILE', TEST_PRODUCTS_FILE)
    monkeypatch.setattr(app, 'SALES_FILE', TEST_SALES_FILE)

def test_load_data():
    users = app.load_data(TEST_USER_FILE)
    assert users == [['testuser', 'testpass']]

def test_save_data():
    app.save_data(TEST_BRANCHES_FILE, [['5', 'Branch B', 'Location B']], headers=['Branch ID', 'Branch Name', 'Location'])
    branches = app.load_data(TEST_BRANCHES_FILE)
    assert ['5', 'Branch B', 'Location B'] in branches

def test_login_success(monkeypatch):
    inputs = iter(['testuser', 'testpass'])
    monkeypatch.setattr('builtins.input', lambda _: next(inputs))
    assert app.login() is True

def test_login_failure(monkeypatch):
    inputs = iter(['wronguser', 'wrongpass'])
    monkeypatch.setattr('builtins.input', lambda _: next(inputs))
    assert app.login() is False

def test_monthly_sales_analysis(capsys):
    app.monthly_sales_analysis('4')
    captured = capsys.readouterr()
    assert "Monthly Sales Analysis" in captured.out

def test_price_analysis(capsys):
    app.price_analysis('4')
    captured = capsys.readouterr()
    assert "Price Analysis" in captured.out

def test_weekly_sales_analysis(capsys):
    app.weekly_sales_analysis()
    captured = capsys.readouterr()
    assert "Weekly Sales Analysis" in captured.out

def test_total_sales_amount_analysis(capsys):
    app.total_sales_amount_analysis()
    captured = capsys.readouterr()
    assert "Total Sales Amount" in captured.out

def test_all_branches_monthly_sales_analysis():
    try:
        app.all_branches_monthly_sales_analysis()
    except Exception as e:
        pytest.fail(f"all_branches_monthly_sales_analysis() raised an error: {e}")
