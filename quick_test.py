import importlib
import pandas as pd

print(" Quick System Test")
print("=" * 40)

# Test basic imports
packages = ['pandas', 'numpy', 'plotly']
for package in packages:
    try:
        importlib.import_module(package)
        print(f" {package} - OK")
    except ImportError:
        print(f" {package} - Missing")

# Test Evidently
try:
    from evidently.report import Report
    print(" evidently - FULLY WORKING")
except ImportError:
    print(" evidently - Partial or missing")

# Test data files
try:
    ref_data = pd.read_csv('reference_data.csv')
    curr_data = pd.read_csv('current_data.csv')
    print(" Data files - OK")
    print(f"   Reference: {len(ref_data)} records")
    print(f"   Current: {len(curr_data)} records")
except FileNotFoundError:
    print("Data files - Missing")

print("\n" + "=" * 40)
print("Run 'python demo_script_light.py' for data quality analysis")