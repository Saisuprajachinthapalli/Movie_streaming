import pandas as pd
import numpy as np
import os
import json
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

print(" COMPREHENSIVE MOVIE STREAMING DATA QUALITY MONITOR")
print("=" * 60)

class ComprehensiveDataMonitor:
    def __init__(self):
        self.reference_data = None
        self.current_data = None
        self.analysis_results = {}
        
    def load_data(self):
        """Load and validate data"""
        try:
            self.reference_data = pd.read_csv('reference_data.csv')
            self.current_data = pd.read_csv('current_data.csv')
            print(" Data loaded successfully!")
            print(f"   Reference data: {len(self.reference_data)} records")
            print(f"   Current data: {len(self.current_data)} records")
            return True
        except FileNotFoundError:
            print("Data files not found. Please run generate_sample_data.py first.")
            return False
    
    def run_comprehensive_analysis(self):
        """Run all analyses"""
        print("\n" + "="*50)
        print(" COMPREHENSIVE DATA QUALITY ANALYSIS")
        print("="*50)
        
        self.analyze_data_quality()
        self.analyze_data_drift()
        self.business_logic_validation()
        self.generate_visualizations()
        self.create_html_report()
        
    def analyze_data_quality(self):
        """Comprehensive data quality analysis"""
        print("\n DATA QUALITY ANALYSIS")
        print("-" * 30)
        
        issues = []
        metrics = {}
        
        # 1. Missing Values Analysis
        missing_data = self.current_data.isnull().sum()
        missing_percentage = (missing_data / len(self.current_data)) * 100
        
        print("\n Missing Values:")
        for col, count in missing_data.items():
            if count > 0:
                issue = f"Missing values in '{col}': {count} ({missing_percentage[col]:.1f}%)"
                issues.append(issue)
                print(f" {issue}")
            else:
                print(f" {col}: No missing values")
        
        # 2. Value Range Validation
        print("\n Value Ranges:")
        
        # Watch duration validation
        valid_duration = self.current_data['watch_duration_minutes'].between(1, 500)
        invalid_duration = ~valid_duration
        if invalid_duration.sum() > 0:
            issue = f"Invalid watch duration: {invalid_duration.sum()} records outside 1-500 minutes"
            issues.append(issue)
            print(f" {issue}")
        else:
            print(" Watch duration: All values valid")
        
        # User rating validation
        valid_ratings = self.current_data['user_rating'].between(1, 5)
        invalid_ratings = ~valid_ratings
        if invalid_ratings.sum() > 0:
            issue = f"Invalid user ratings: {invalid_ratings.sum()} records outside 1-5 range"
            issues.append(issue)
            print(f" {issue}")
        else:
            print(" User ratings: All values valid")
        
        # Buffering count validation
        negative_buffering = (self.current_data['buffering_count'] < 0).sum()
        if negative_buffering > 0:
            issue = f"Negative buffering: {negative_buffering} impossible negative values"
            issues.append(issue)
            print(f" {issue}")
        else:
            print(" Buffering count: No negative values")
        
        # 3. Data Format Validation
        print("\n Data Formats:")
        
        valid_user_ids = self.current_data['user_id'].str.match(r'^user_\d+$', na=False)
        if not valid_user_ids.all():
            invalid_count = (~valid_user_ids).sum()
            issue = f"Invalid user IDs: {invalid_count} records with wrong format"
            issues.append(issue)
            print(f" {issue}")
        else:
            print(" User IDs: All formats correct")
        
        valid_movie_ids = self.current_data['movie_id'].str.match(r'^movie_\d+$', na=False)
        if not valid_movie_ids.all():
            invalid_count = (~valid_movie_ids).sum()
            issue = f"Invalid movie IDs: {invalid_count} records with wrong format"
            issues.append(issue)
            print(f" {issue}")
        else:
            print(" Movie IDs: All formats correct")
        
        # 4. Business Logic Validation
        print("\n Business Logic:")
        
        valid_genres = ['Action', 'Comedy', 'Drama', 'Sci-Fi', 'Horror', 'Romance', 'Documentary']
        invalid_genres = ~self.current_data['genre'].isin(valid_genres)
        if invalid_genres.sum() > 0:
            issue = f"Invalid genres: {invalid_genres.sum()} records with unknown genres"
            issues.append(issue)
            invalid_genre_types = self.current_data[invalid_genres]['genre'].unique()
            print(f" {issue}")
            print(f"   Found: {list(invalid_genre_types)}")
        else:
            print(" Genres: All values valid")
        
        # Store results
        self.analysis_results['data_quality'] = {
            'issues': issues,
            'total_issues': len(issues),
            'metrics': {
                'total_records': len(self.current_data),
                'missing_values_total': missing_data.sum(),
                'invalid_ranges_total': invalid_duration.sum() + invalid_ratings.sum() + negative_buffering.sum()
            }
        }
        
        return issues
    
    def analyze_data_drift(self):
        """Analyze statistical drift between reference and current data"""
        print("\n" + "="*50)
        print(" DATA DRIFT ANALYSIS")
        print("="*50)
        
        drift_results = {}
        numeric_columns = ['watch_duration_minutes', 'user_rating', 'buffering_count']
        
        print("\n Statistical Comparison:")
        print("-" * 25)
        
        for col in numeric_columns:
            if col in self.reference_data.columns and col in self.current_data.columns:
                ref_data = self.reference_data[col].dropna()
                curr_data = self.current_data[col].dropna()
                
                ref_mean = ref_data.mean()
                curr_mean = curr_data.mean()
                change_pct = ((curr_mean - ref_mean) / ref_mean) * 100
                
                ref_std = ref_data.std()
                curr_std = curr_data.std()
                
                # Simple drift detection (threshold: 10% change in mean or 20% change in std)
                mean_drift_detected = abs(change_pct) > 10
                std_drift_detected = abs((curr_std - ref_std) / ref_std) * 100 > 20
                
                drift_results[col] = {
                    'reference_mean': ref_mean,
                    'current_mean': curr_mean,
                    'change_percentage': change_pct,
                    'mean_drift': mean_drift_detected,
                    'std_drift': std_drift_detected
                }
                
                print(f"\n{col}:")
                print(f"  Reference: {ref_mean:.2f} ± {ref_std:.2f}")
                print(f"  Current:   {curr_mean:.2f} ± {curr_std:.2f}")
                print(f"  Change:    {change_pct:+.1f}%")
                
                if mean_drift_detected:
                    print(f"    SIGNIFICANT MEAN DRIFT DETECTED!")
                if std_drift_detected:
                    print(f"    SIGNIFICANT VARIABILITY DRIFT DETECTED!")
        
        # Categorical drift analysis
        print("\n Categorical Distribution Changes:")
        print("-" * 35)
        
        categorical_columns = ['genre', 'device_type', 'stream_quality']
        for col in categorical_columns:
            if col in self.reference_data.columns and col in self.current_data.columns:
                ref_dist = self.reference_data[col].value_counts(normalize=True).head(5)
                curr_dist = self.current_data[col].value_counts(normalize=True).head(5)
                
                print(f"\n{col} distribution:")
                print("  Top categories (Reference):")
                for category, percentage in ref_dist.items():
                    print(f"    {category}: {percentage:.1%}")
                print("  Top categories (Current):")
                for category, percentage in curr_dist.items():
                    print(f"    {category}: {percentage:.1%}")
        
        self.analysis_results['data_drift'] = drift_results
        return drift_results
    
    def business_logic_validation(self):
        """Domain-specific business rule validation"""
        print("\n" + "="*50)
        print(" BUSINESS LOGIC VALIDATION")
        print("="*50)
        
        business_issues = []
        
        print("\n Streaming Service Business Rules:")
        print("-" * 35)
        
        # Rule 1: Watch duration vs streaming quality
        high_quality_long_watches = self.current_data[
            (self.current_data['stream_quality'].isin(['HD', '4K'])) & 
            (self.current_data['watch_duration_minutes'] < 5)
        ]
        if len(high_quality_long_watches) > 0:
            issue = f"Short watches in high quality: {len(high_quality_long_watches)} records (potential bandwidth waste)"
            business_issues.append(issue)
            print(f" {issue}")
        else:
            print(" High quality streams have appropriate watch durations")
        
        # Rule 2: Rating consistency
        high_rating_low_watch = self.current_data[
            (self.current_data['user_rating'] >= 4) & 
            (self.current_data['watch_duration_minutes'] < 10)
        ]
        if len(high_rating_low_watch) > 0:
            issue = f"High ratings with short watches: {len(high_rating_low_watch)} records (potential rating manipulation)"
            business_issues.append(issue)
            print(f" {issue}")
        else:
            print(" Rating consistency: High ratings correlate with longer watches")
        
        # Rule 3: Device usage patterns
        mobile_long_watches = self.current_data[
            (self.current_data['device_type'] == 'mobile') & 
            (self.current_data['watch_duration_minutes'] > 120)
        ]
        if len(mobile_long_watches) > 0:
            issue = f"Very long mobile watches: {len(mobile_long_watches)} records (>2 hours, unusual pattern)"
            business_issues.append(issue)
            print(f" {issue}")
        else:
            print(" Mobile device usage patterns are normal")
        
        self.analysis_results['business_logic'] = {
            'issues': business_issues,
            'total_issues': len(business_issues)
        }
        
        return business_issues
    
    def generate_visualizations(self):
        """Create interactive visualizations"""
        print("\n" + "="*50)
        print(" GENERATING VISUALIZATIONS")
        print("="*50)
        
        # 1. Data Quality Issues Summary
        quality_issues = self.analysis_results.get('data_quality', {}).get('issues', [])
        issue_categories = {}
        
        for issue in quality_issues:
            category = issue.split(':')[0] if ':' in issue else 'Other'
            issue_categories[category] = issue_categories.get(category, 0) + 1
        
        if issue_categories:
            fig = px.bar(
                x=list(issue_categories.keys()),
                y=list(issue_categories.values()),
                title="Data Quality Issues by Category",
                labels={'x': 'Issue Category', 'y': 'Number of Issues'}
            )
            fig.write_html("quality_issues_chart.html")
            print(" Created: quality_issues_chart.html")
        
        # 2. Watch Duration Distribution
        fig = px.histogram(
            self.current_data, 
            x='watch_duration_minutes',
            title='Distribution of Watch Durations',
            nbins=50
        )
        fig.write_html("watch_duration_distribution.html")
        print(" Created: watch_duration_distribution.html")
        
        # 3. Genre Popularity
        genre_counts = self.current_data['genre'].value_counts().head(10)
        fig = px.pie(
            values=genre_counts.values,
            names=genre_counts.index,
            title='Top 10 Genre Distribution'
        )
        fig.write_html("genre_distribution.html")
        print(" Created: genre_distribution.html")
        
        # 4. Device Usage
        device_counts = self.current_data['device_type'].value_counts()
        fig = px.bar(
            x=device_counts.index,
            y=device_counts.values,
            title='Device Type Usage Distribution'
        )
        fig.write_html("device_usage.html")
        print(" Created: device_usage.html")
    
    def create_html_report(self):
        """Generate comprehensive HTML report"""
        print("\n" + "="*50)
        print(" GENERATING COMPREHENSIVE REPORT")
        print("="*50)
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Movie Streaming Data Quality Report</title>
            <style>
                body {{ 
                    font-family: 'Segoe UI', Arial, sans-serif; 
                    margin: 0; 
                    padding: 0; 
                    background: #f5f5f5;
                }}
                .container {{ 
                    max-width: 1200px; 
                    margin: 0 auto; 
                    padding: 20px;
                }}
                .header {{ 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white; 
                    padding: 30px; 
                    border-radius: 10px;
                    margin-bottom: 30px;
                    text-align: center;
                }}
                .section {{ 
                    background: white; 
                    margin: 20px 0; 
                    padding: 25px; 
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .issue {{ 
                    color: #e74c3c; 
                    margin: 8px 0; 
                    padding: 8px;
                    background: #fdf2f2;
                    border-left: 4px solid #e74c3c;
                }}
                .good {{ 
                    color: #27ae60; 
                    margin: 8px 0;
                    padding: 8px;
                    background: #f2fdf2;
                    border-left: 4px solid #27ae60;
                }}
                .metric {{ 
                    background: #f8f9fa; 
                    padding: 15px; 
                    margin: 10px 0; 
                    border-radius: 8px;
                    border-left: 4px solid #3498db;
                }}
                .warning {{ 
                    background: #fff3cd; 
                    border-left: 4px solid #ffc107;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 8px;
                }}
                h2 {{ color: #2c3e50; border-bottom: 2px solid #ecf0f1; padding-bottom: 10px; }}
                .summary-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 15px;
                    margin: 20px 0;
                }}
                .summary-card {{
                    background: white;
                    padding: 20px;
                    border-radius: 8px;
                    text-align: center;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                }}
                .summary-card.good {{ border-top: 4px solid #27ae60; }}
                .summary-card.warning {{ border-top: 4px solid #f39c12; }}
                .summary-card.error {{ border-top: 4px solid #e74c3c; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1> Movie Streaming Data Quality Report</h1>
                    <p>Comprehensive Analysis of Streaming Service Data</p>
                    <p><strong>Generated:</strong> {timestamp}</p>
                </div>
                
                <div class="summary-grid">
                    <div class="summary-card {'error' if self.analysis_results['data_quality']['total_issues'] > 0 else 'good'}">
                        <h3>Data Quality Issues</h3>
                        <p style="font-size: 2em; margin: 10px 0;">{self.analysis_results['data_quality']['total_issues']}</p>
                    </div>
                    <div class="summary-card">
                        <h3>Total Records</h3>
                        <p style="font-size: 2em; margin: 10px 0;">{len(self.current_data):,}</p>
                    </div>
                    <div class="summary-card">
                        <h3>Data Columns</h3>
                        <p style="font-size: 2em; margin: 10px 0;">{len(self.current_data.columns)}</p>
                    </div>
                    <div class="summary-card {'warning' if self.analysis_results.get('business_logic', {}).get('total_issues', 0) > 0 else 'good'}">
                        <h3>Business Rule Violations</h3>
                        <p style="font-size: 2em; margin: 10px 0;">{self.analysis_results.get('business_logic', {}).get('total_issues', 0)}</p>
                    </div>
                </div>
        """
        
        # Data Quality Section
        html_content += """
                <div class="section">
                    <h2> Data Quality Analysis</h2>
        """
        
        quality_issues = self.analysis_results['data_quality']['issues']
        if quality_issues:
            html_content += "<h3> Issues Found:</h3>"
            for issue in quality_issues:
                html_content += f'<div class="issue">• {issue}</div>'
        else:
            html_content += '<div class="good"> No data quality issues found!</div>'
        
        html_content += """
                </div>
        """
        
        # Data Drift Section
        html_content += """
                <div class="section">
                    <h2> Data Drift Analysis</h2>
        """
        
        drift_results = self.analysis_results.get('data_drift', {})
        if drift_results:
            for col, results in drift_results.items():
                status_class = "warning" if results['mean_drift'] or results['std_drift'] else "good"
                html_content += f"""
                    <div class="metric {status_class}">
                        <h3>{col}</h3>
                        <p>Reference Mean: {results['reference_mean']:.2f}</p>
                        <p>Current Mean: {results['current_mean']:.2f}</p>
                        <p>Change: {results['change_percentage']:+.1f}%</p>
                        {"<p> Significant drift detected</p>" if results['mean_drift'] or results['std_drift'] else "<p>✅ No significant drift</p>"}
                    </div>
                """
        else:
            html_content += '<div class="good"> No significant data drift detected</div>'
        
        html_content += """
                </div>
        """
        
        # Business Logic Section
        html_content += """
                <div class="section">
                    <h2> Business Logic Validation</h2>
        """
        
        business_issues = self.analysis_results.get('business_logic', {}).get('issues', [])
        if business_issues:
            html_content += "<h3>Business Rule Violations:</h3>"
            for issue in business_issues:
                html_content += f'<div class="issue">• {issue}</div>'
        else:
            html_content += '<div class="good"> All business rules satisfied</div>'
        
        html_content += """
                </div>
                
                <div class="section">
                    <h2> Recommendations</h2>
                    <div class="metric">
                        <h3>Immediate Actions:</h3>
                        <p>• Investigate and fix data quality issues in the collection pipeline</p>
                        <p>• Review business rule violations for potential fraud or system issues</p>
                        <p>• Monitor data drift metrics for significant changes</p>
                        <p>• Implement automated data validation checks</p>
                    </div>
                </div>
                
                <div class="section">
                    <h2> Generated Visualizations</h2>
                    <p>The following interactive charts have been generated:</p>
                    <ul>
                        <li><a href="quality_issues_chart.html" target="_blank">Data Quality Issues Chart</a></li>
                        <li><a href="watch_duration_distribution.html" target="_blank">Watch Duration Distribution</a></li>
                        <li><a href="genre_distribution.html" target="_blank">Genre Popularity Distribution</a></li>
                        <li><a href="device_usage.html" target="_blank">Device Usage Patterns</a></li>
                    </ul>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open('comprehensive_report.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(" Created: comprehensive_report.html")
        print(" All visualizations generated!")
    
    def run(self):
        """Main execution method"""
        if not self.load_data():
            return
        
        self.run_comprehensive_analysis()
        
        print("\n" + "="*60)
        print(" COMPREHENSIVE ANALYSIS COMPLETE!")
        print("="*60)
        print("\n Generated Files:")
        print("  • comprehensive_report.html - Main analysis report")
        print("  • quality_issues_chart.html - Data quality issues visualization")
        print("  • watch_duration_distribution.html - Watch patterns")
        print("  • genre_distribution.html - Content popularity")
        print("  • device_usage.html - Platform usage analysis")
        print("\n Summary:")
        print(f"  • Data Quality Issues: {self.analysis_results['data_quality']['total_issues']}")
        print(f"  • Business Rule Violations: {self.analysis_results.get('business_logic', {}).get('total_issues', 0)}")
        print(f"  • Records Analyzed: {len(self.current_data):,}")
        print("\n Open 'comprehensive_report.html' in your browser to view the full report!")

def main():
    monitor = ComprehensiveDataMonitor()
    monitor.run()

if __name__ == "__main__":
    main()