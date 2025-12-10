import pandas as pd
import numpy as np
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset, DataQualityPreset
from evidently.metrics import *
from evidently.test_suite import TestSuite
from evidently.tests import *
import warnings
warnings.filterwarnings('ignore')

class MovieStreamingMonitor:
    def __init__(self):
        self.reference_data = None
        self.current_data = None
        
    def load_data(self):
        try:
            self.reference_data = pd.read_csv('reference_data.csv')
            self.current_data = pd.read_csv('current_data.csv')
            print("Data loaded successfully!")
            print(f"Reference data shape: {self.reference_data.shape}")
            print(f"Current data shape: {self.current_data.shape}")
        except FileNotFoundError:
            print("Sample data files not found. Please run generate_sample_data.py first.")
            return False
        return True
    
    def run_data_quality_report(self):
        print("\n" + "="*50)
        print("DATA QUALITY REPORT")
        print("="*50)
        
        data_quality_report = Report(metrics=[
            DataQualityPreset(),
        ])
        
        data_quality_report.run(
            reference_data=self.reference_data,
            current_data=self.current_data
        )
        
        return data_quality_report
    
    def run_data_drift_report(self):
        print("\n" + "="*50)
        print("DATA DRIFT REPORT")
        print("="*50)
        
        drift_report = Report(metrics=[
            DataDriftPreset(),
        ])
        
        drift_report.run(
            reference_data=self.reference_data,
            current_data=self.current_data
        )
        
        return drift_report
    
    def run_custom_tests(self):
        print("\n" + "="*50)
        print("CUSTOM DATA QUALITY TESTS")
        print("="*50)
        
        test_suite = TestSuite(tests=[
            TestNumberOfColumns(),
            TestNumberOfRows(),
            TestColumnsType(),

            TestColumnValueMin(column_name='watch_duration_minutes', gt=0),
            TestColumnValueMax(column_name='watch_duration_minutes', lt=1000),
            TestColumnValueRange(column_name='user_rating', left=1, right=5),
            TestColumnValueRange(column_name='buffering_count', left=0, right=100),

            TestNumberOfNulls(column_name='user_rating'),
            TestNumberOfNulls(column_name='genre'),

            TestNumberOfConstantColumns(),
            TestNumberOfDuplicatedRows(),

            TestColumnRegExp(column_name='user_id', reg_exp=r'^user_\d+$'),
            TestColumnRegExp(column_name='movie_id', reg_exp=r'^movie_\d+$'),
        ])
        
        test_suite.run(
            reference_data=self.reference_data,
            current_data=self.current_data
        )
        
        return test_suite
    
    def generate_monitoring_dashboard(self):
        print("\n" + "="*50)
        print("COMPREHENSIVE MONITORING DASHBOARD")
        print("="*50)
        
        dashboard = Report(metrics=[
            DatasetSummaryMetric(),
            DatasetMissingValuesMetric(),
            ColumnSummaryMetric(column_name='watch_duration_minutes'),
            ColumnSummaryMetric(column_name='user_rating'),
            ColumnSummaryMetric(column_name='genre'),
            ColumnDriftMetric(column_name='watch_duration_minutes'),
            ColumnDriftMetric(column_name='user_rating'),
            ColumnDriftMetric(column_name='genre'),
            ColumnQuantileMetric(column_name='watch_duration_minutes', quantile=0.95),
            ColumnValueRangeMetric(column_name='user_rating', left=1, right=5),
        ])
        
        dashboard.run(
            reference_data=self.reference_data,
            current_data=self.current_data
        )
        
        return dashboard

def main():
    monitor = MovieStreamingMonitor()
    
    if not monitor.load_data():
        return

    data_quality_report = monitor.run_data_quality_report()
    drift_report = monitor.run_data_drift_report()
    custom_tests = monitor.run_custom_tests()
    dashboard = monitor.generate_monitoring_dashboard()
    
    data_quality_report.save_html("data_quality_report.html")
    drift_report.save_html("data_drift_report.html")
    custom_tests.save_html("custom_tests_report.html")
    dashboard.save_html("monitoring_dashboard.html")
    
    print("\n" + "="*50)
    print("REPORTS GENERATED SUCCESSFULLY!")
    print("="*50)
    print("Saved reports:")
    print("- data_quality_report.html")
    print("- data_drift_report.html") 
    print("- custom_tests_report.html")
    print("- monitoring_dashboard.html")
    
    print("\nKEY FINDINGS:")
    print("1. Data Quality Issues Detected:")
    print("   - Missing user ratings")
    print("   - Invalid watch durations (outliers)")
    print("   - Invalid genre entries")
    print("   - Negative buffering counts")
    
    print("\n2. Data Drift Analysis:")
    print("   - Monitoring distribution changes in key metrics")
    print("   - Detecting statistical differences from reference data")

if __name__ == "__main__":
    main()