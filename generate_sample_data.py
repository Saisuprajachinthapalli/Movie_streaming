import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_movie_streaming_data(num_records=1000):
    genres = ['Action', 'Comedy', 'Drama', 'Sci-Fi', 'Horror', 'Romance', 'Documentary']

    age_groups = ['18-25', '26-35', '36-45', '46-55', '55+']
    countries = ['US', 'UK', 'Canada', 'Australia', 'Germany', 'France']
    
    data = []
    
    for i in range(num_records):
        record = {
            'user_id': f'user_{random.randint(1000, 9999)}',
            'movie_id': f'movie_{random.randint(1, 500)}',
            'genre': random.choice(genres),
            'watch_duration_minutes': random.randint(5, 180),
            'user_rating': random.randint(1, 5),
            'user_age_group': random.choice(age_groups),
            'user_country': random.choice(countries),
            'timestamp': datetime.now() - timedelta(days=random.randint(0, 30)),
            'device_type': random.choice(['mobile', 'desktop', 'tablet', 'smart_tv']),
            'stream_quality': random.choice(['SD', 'HD', '4K']),
            'buffering_count': random.randint(0, 5)
        }
        data.append(record)
    
    return pd.DataFrame(data)

def generate_reference_data():
    df = generate_movie_streaming_data(5000)
    return df

def generate_current_data_with_issues():
    df = generate_movie_streaming_data(3000)

    df.loc[df.sample(frac=0.1).index, 'user_rating'] = np.nan

    df.loc[df.sample(frac=0.05).index, 'watch_duration_minutes'] = 1000

    invalid_genres = ['Unknown', 'Mixed', '']
    df.loc[df.sample(frac=0.08).index, 'genre'] = random.choice(invalid_genres)

    df.loc[df.sample(frac=0.03).index, 'buffering_count'] = -1
    
    return df

if __name__ == "__main__":
    reference_df = generate_reference_data()
    current_df = generate_current_data_with_issues()
    
    reference_df.to_csv('reference_data.csv', index=False)
    current_df.to_csv('current_data.csv', index=False)
    
    print("Sample datasets generated:")
    print(f"Reference data: {len(reference_df)} records")
    print(f"Current data: {len(current_df)} records")
    print("\nSample of current data with issues:")
    print(current_df.head(10))