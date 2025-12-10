import streamlit as st
import pandas as pd
import plotly.express as px
from evidently.report import Report
from evidently.metric_preset import DataQualityPreset, DataDriftPreset

st.set_page_config(page_title="Movie Streaming Data Monitor", layout="wide")

st.title(" Movie Streaming Data Quality Monitor")
st.markdown("Monitoring data quality and drift for streaming service analytics")

@st.cache_data
def load_data():
    reference_data = pd.read_csv('reference_data.csv')
    current_data = pd.read_csv('current_data.csv')
    return reference_data, current_data

def main():
    reference_data, current_data = load_data()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Reference Records", len(reference_data))
    with col2:
        st.metric("Current Records", len(current_data))

    st.subheader(" Data Overview")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Data Quality", "Data Drift", "Distributions", "Raw Data"])
    
    with tab1:
        st.write("### Data Quality Report")

        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            missing_ratings = current_data['user_rating'].isna().sum()
            st.metric("Missing Ratings", missing_ratings)
        
        with col2:
            invalid_duration = (current_data['watch_duration_minutes'] > 500).sum()
            st.metric("Invalid Durations", invalid_duration)
        
        with col3:
            invalid_buffering = (current_data['buffering_count'] < 0).sum()
            st.metric("Invalid Buffering", invalid_buffering)
        
        with col4:
            unique_genres = current_data['genre'].nunique()
            st.metric("Unique Genres", unique_genres)
    
    with tab2:
        st.write("### Data Drift Analysis")

        ref_avg_duration = reference_data['watch_duration_minutes'].mean()
        curr_avg_duration = current_data['watch_duration_minutes'].mean()
        duration_drift = ((curr_avg_duration - ref_avg_duration) / ref_avg_duration) * 100
        
        ref_avg_rating = reference_data['user_rating'].mean()
        curr_avg_rating = current_data['user_rating'].mean()
        rating_drift = ((curr_avg_rating - ref_avg_rating) / ref_avg_rating) * 100
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Avg Watch Duration Drift", f"{duration_drift:.1f}%")
            st.write(f"Reference: {ref_avg_duration:.1f} min")
            st.write(f"Current: {curr_avg_duration:.1f} min")
        
        with col2:
            st.metric("Avg Rating Drift", f"{rating_drift:.1f}%")
            st.write(f"Reference: {ref_avg_rating:.1f}")
            st.write(f"Current: {curr_avg_rating:.1f}")
    
    with tab3:
        st.write("### Feature Distributions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.histogram(current_data, x='watch_duration_minutes', 
                             title='Watch Duration Distribution')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.histogram(current_data, x='user_rating',
                             title='User Rating Distribution')
            st.plotly_chart(fig, use_container_width=True)
        
        col3, col4 = st.columns(2)
        
        with col3:
            genre_counts = current_data['genre'].value_counts()
            fig = px.pie(values=genre_counts.values, names=genre_counts.index,
                       title='Genre Distribution')
            st.plotly_chart(fig, use_container_width=True)
        
        with col4:
            device_counts = current_data['device_type'].value_counts()
            fig = px.bar(x=device_counts.index, y=device_counts.values,
                       title='Device Type Distribution')
            st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.write("### Raw Data Sample")
        st.dataframe(current_data.head(20))

if __name__ == "__main__":
    main()