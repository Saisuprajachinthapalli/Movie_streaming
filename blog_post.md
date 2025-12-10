# Monitoring Data Quality in Movie Streaming with Evidently AI

## Introduction

In the competitive world of movie streaming services, data quality issues can silently sabotage recommendation algorithms, user experience analytics, and business intelligence. As a streaming platform grows, ensuring the reliability of data flowing through ML systems becomes crucial. In this post, we'll explore **Evidently AI**, an open-source tool for monitoring and testing data in production ML systems, applied to a movie streaming scenario.

## The Problem: Silent Data Quality Issues

streaming service collects terabytes of user interaction data daily:
- Watch durations
- User ratings  
- Genre preferences
- Device information
- Streaming quality metrics

When this data develops quality issues—missing values, outliers, schema changes—your ML models start making poor recommendations, A/B tests become unreliable, and business metrics lose meaning. Traditional monitoring often misses these subtle data problems until it's too late.

## What is Evidently AI?

Evidently AI is an open-source Python library that helps:
- **Monitor data quality** and detect anomalies
- **Track data drift** in production systems
- **Validate data** against business rules
- **Generate interactive reports** for stakeholders

## Hands-on: Monitoring Movie Streaming Data

### Setting Up Our Demo

Let's create a simulated movie streaming environment:

```python

reference_data = generate_reference_data()  
current_data = generate_current_data_with_issues()  