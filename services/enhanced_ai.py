"""
Enhanced AI Service with Advanced Features
- Anomaly detection for fraud/spike detection
- Emission source classification
- Carbon reduction recommendation engine
- Forecasts with confidence intervals
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class EnhancedCarbonAI:
    """Enhanced AI with anomaly detection, classification, and advanced predictions"""

    def __init__(self):
        self.model_path = 'models/trained_models'
        self.prediction_model = None
        self.anomaly_detector = None
        self.source_classifier = None
        self.scaler = None
        self.load_models()

    def load_models(self):
        """Load or initialize all AI models"""
        try:
            if os.path.exists(f'{self.model_path}/carbon_predictor.pkl'):
                self.prediction_model = joblib.load(f'{self.model_path}/carbon_predictor.pkl')
                self.scaler = joblib.load(f'{self.model_path}/scaler.pkl')
                print("[OK] Prediction model loaded")

            if os.path.exists(f'{self.model_path}/anomaly_detector.pkl'):
                self.anomaly_detector = joblib.load(f'{self.model_path}/anomaly_detector.pkl')
                print("[OK] Anomaly detector loaded")
            else:
                self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)

        except Exception as e:
            print(f"[WARNING] Model loading: {e}")

    def detect_anomaly(self, emission_value, historical_data=None):
        """
        Detect if emission value is anomalous (spike/fraud/faulty sensor)

        Returns:
            {
                'is_anomaly': bool,
                'anomaly_score': float,
                'severity': 'low'|'medium'|'high',
                'reason': str
            }
        """
        try:
            # If no historical data, use simple threshold
            if historical_data is None or len(historical_data) == 0:
                # First-time entry, cannot determine anomaly
                return {
                    'is_anomaly': False,
                    'anomaly_score': 0.0,
                    'severity': 'none',
                    'reason': 'Insufficient historical data for comparison'
                }

            # Calculate statistics
            mean_emission = np.mean(historical_data)
            std_emission = np.std(historical_data)

            # Z-score method
            if std_emission > 0:
                z_score = abs((emission_value - mean_emission) / std_emission)
            else:
                z_score = 0

            # Determine anomaly
            is_anomaly = z_score > 3  # 3 standard deviations

            # Calculate percentage deviation
            if mean_emission > 0:
                deviation_pct = ((emission_value - mean_emission) / mean_emission) * 100
            else:
                deviation_pct = 0

            # Determine severity
            if z_score > 4:
                severity = 'high'
                reason = f'Extreme spike detected: {deviation_pct:.1f}% above average. Possible data error or major incident.'
            elif z_score > 3:
                severity = 'medium'
                reason = f'Significant increase: {deviation_pct:.1f}% above average. Review recommended.'
            elif z_score > 2:
                severity = 'low'
                reason = f'Moderate variation: {deviation_pct:.1f}% from average. Within acceptable range.'
            else:
                severity = 'none'
                reason = 'Normal emission pattern'

            return {
                'is_anomaly': is_anomaly,
                'anomaly_score': float(z_score),
                'severity': severity,
                'reason': reason,
                'deviation_percentage': float(deviation_pct),
                'average_emission': float(mean_emission)
            }

        except Exception as e:
            print(f"Anomaly detection error: {e}")
            return {
                'is_anomaly': False,
                'anomaly_score': 0.0,
                'severity': 'none',
                'reason': 'Error in anomaly detection'
            }

    def classify_emission_source(self, emission_amount, activity_type=None):
        """
        Classify emission sources: electricity, transport, manufacturing, etc.

        Returns breakdown of likely emission sources
        """
        # Default breakdown based on activity type and emission amount
        classifications = {
            'Manufacturing': {
                'electricity': 0.35,
                'machinery': 0.30,
                'transport': 0.20,
                'heating': 0.10,
                'other': 0.05
            },
            'Transportation': {
                'fuel': 0.70,
                'vehicle_maintenance': 0.15,
                'electricity': 0.10,
                'other': 0.05
            },
            'Agriculture': {
                'livestock': 0.40,
                'machinery': 0.25,
                'fertilizers': 0.20,
                'transport': 0.10,
                'other': 0.05
            },
            'Energy': {
                'electricity_generation': 0.60,
                'transmission_loss': 0.20,
                'infrastructure': 0.15,
                'other': 0.05
            },
            'Default': {
                'electricity': 0.40,
                'transport': 0.30,
                'heating': 0.15,
                'processes': 0.10,
                'other': 0.05
            }
        }

        # Get breakdown for activity type
        breakdown = classifications.get(activity_type, classifications['Default'])

        # Calculate actual amounts
        source_amounts = {
            source: emission_amount * percentage
            for source, percentage in breakdown.items()
        }

        return {
            'total_emission': emission_amount,
            'activity_type': activity_type or 'General',
            'sources': [
                {
                    'name': source.replace('_', ' ').title(),
                    'amount': amount,
                    'percentage': breakdown[source] * 100
                }
                for source, amount in source_amounts.items()
            ]
        }

    def generate_reduction_recommendations(self, emission_data, historical_pattern=None):
        """
        Generate AI-powered carbon reduction recommendations
        Based on emission patterns, activity type, and industry best practices
        """
        recommendations = []

        emission_amount = emission_data.get('carbon_emission', 0)
        activity_type = emission_data.get('activity_type', 'General')

        # Categorize emission level
        if emission_amount > 10000:
            emission_level = 'high'
        elif emission_amount > 5000:
            emission_level = 'medium'
        else:
            emission_level = 'low'

        # High emission recommendations
        if emission_level == 'high':
            recommendations.extend([
                {
                    'title': '🔋 Transition to Renewable Energy',
                    'priority': 'critical',
                    'potential_reduction': '30-40%',
                    'timeframe': '6-12 months',
                    'description': 'Switch to solar/wind power for major operations',
                    'actions': [
                        'Conduct renewable energy audit',
                        'Install solar panels on facilities',
                        'Negotiate green energy contracts',
                        'Set up energy monitoring systems'
                    ],
                    'estimated_cost': 'High',
                    'roi_period': '3-5 years'
                },
                {
                    'title': '🏭 Optimize Industrial Processes',
                    'priority': 'high',
                    'potential_reduction': '15-25%',
                    'timeframe': '3-6 months',
                    'description': 'Improve efficiency of energy-intensive processes',
                    'actions': [
                        'Upgrade to energy-efficient machinery',
                        'Implement waste heat recovery',
                        'Optimize production schedules',
                        'Regular maintenance to prevent inefficiencies'
                    ],
                    'estimated_cost': 'Medium',
                    'roi_period': '1-2 years'
                }
            ])

        # Activity-specific recommendations
        activity_recommendations = {
            'Manufacturing': {
                'title': '⚙️ Smart Manufacturing Upgrades',
                'priority': 'high',
                'potential_reduction': '20-30%',
                'timeframe': '4-8 months',
                'description': 'Implement IoT sensors and automation for efficiency',
                'actions': [
                    'Install smart meters and sensors',
                    'Implement predictive maintenance',
                    'Optimize supply chain logistics',
                    'Use AI for production optimization'
                ]
            },
            'Transportation': {
                'title': '🚗 Fleet Electrification',
                'priority': 'high',
                'potential_reduction': '40-60%',
                'timeframe': '12-24 months',
                'description': 'Transition to electric or hybrid vehicles',
                'actions': [
                    'Replace diesel vehicles with electric',
                    'Install EV charging infrastructure',
                    'Optimize route planning with AI',
                    'Implement driver training programs'
                ]
            },
            'Agriculture': {
                'title': '🌾 Sustainable Farming Practices',
                'priority': 'high',
                'potential_reduction': '25-35%',
                'timeframe': '6-18 months',
                'description': 'Adopt regenerative agriculture methods',
                'actions': [
                    'Implement precision agriculture',
                    'Use renewable energy for operations',
                    'Optimize fertilizer use',
                    'Invest in carbon sequestration'
                ]
            }
        }

        if activity_type in activity_recommendations:
            recommendations.append(activity_recommendations[activity_type])

        # Universal recommendations
        recommendations.extend([
            {
                'title': '🌳 Carbon Offsetting - Blue Carbon Projects',
                'priority': 'medium',
                'potential_reduction': '100%  offset',
                'timeframe': 'Immediate',
                'description': 'Invest in coastal ecosystem restoration',
                'actions': [
                    'Fund mangrove restoration projects',
                    'Support seagrass bed protection',
                    'Participate in salt marsh conservation',
                    'Track carbon credits via blockchain'
                ],
                'estimated_cost': 'Low-Medium',
                'roi_period': 'Environmental benefit'
            },
            {
                'title': '📊 Implement Carbon Monitoring System',
                'priority': 'medium',
                'potential_reduction': '10-15%',
                'timeframe': '1-2 months',
                'description': 'Real-time tracking and optimization',
                'actions': [
                    'Install IoT sensors for emissions',
                    'Use AI-powered analytics',
                    'Set up automated reporting',
                    'Create reduction targets and KPIs'
                ],
                'estimated_cost': 'Low',
                'roi_period': '6-12 months'
            },
            {
                'title': '💡 Energy Efficiency Improvements',
                'priority': 'medium',
                'potential_reduction': '15-20%',
                'timeframe': '2-4 months',
                'description': 'Quick wins through efficiency measures',
                'actions': [
                    'Switch to LED lighting',
                    'Improve insulation',
                    'Optimize HVAC systems',
                    'Implement energy management software'
                ],
                'estimated_cost': 'Low-Medium',
                'roi_period': '1-2 years'
            }
        ])

        return recommendations

    def predict_with_confidence(self, emission_data, timeframe=12):
        """
        Predict future emissions with confidence intervals
        Returns best case, worst case, and most likely scenarios
        """
        try:
            current_emission = emission_data.get('carbon_emission', 0)
            activity_type = emission_data.get('activity_type', 'General')

            # Base growth rates
            growth_rates = {
                'Manufacturing': 0.02,  # 2% monthly growth
                'Transportation': 0.015,
                'Agriculture': 0.01,
                'Energy': 0.025,
                'Default': 0.015
            }

            base_growth = growth_rates.get(activity_type, growth_rates['Default'])

            predictions = []
            current_date = datetime.now()

            for month in range(1, timeframe + 1):
                future_date = current_date + timedelta(days=30 * month)

                # Best case (20% reduction trajectory)
                best_case = current_emission * (0.98 ** month)

                # Most likely (base growth)
                most_likely = current_emission * ((1 + base_growth) ** month)

                # Worst case (increased emissions)
                worst_case = current_emission * ((1 + base_growth * 2) ** month)

                # Add seasonal variation
                seasonal_factor = 1 + 0.1 * np.sin(2 * np.pi * month / 12)

                predictions.append({
                    'month': month,
                    'date': future_date.strftime('%Y-%m'),
                    'best_case': round(best_case * seasonal_factor, 2),
                    'most_likely': round(most_likely * seasonal_factor, 2),
                    'worst_case': round(worst_case * seasonal_factor, 2),
                    'confidence_interval': {
                        'lower': round(best_case * seasonal_factor, 2),
                        'upper': round(worst_case * seasonal_factor, 2)
                    }
                })

            # Calculate trends
            avg_most_likely = np.mean([p['most_likely'] for p in predictions])
            trend = 'increasing' if avg_most_likely > current_emission else 'stable'

            return {
                'predictions': predictions,
                'summary': {
                    'current_emission': current_emission,
                    'trend': trend,
                    'avg_future_emission': round(avg_most_likely, 2),
                    'best_case_avg': round(np.mean([p['best_case'] for p in predictions]), 2),
                    'worst_case_avg': round(np.mean([p['worst_case'] for p in predictions]), 2)
                }
            }

        except Exception as e:
            print(f"Prediction error: {e}")
            return {'predictions': [], 'summary': {}}


# Create singleton instance
enhanced_ai = EnhancedCarbonAI()

