import numpy as np
import pandas as pd
from datetime import datetime, timedelta, date
from .models import db, HealthMetric, ActivityLog, WellnessReport, User, Reminder
import random
import os

class HealthMonitor:
    def __init__(self):
        self.anomaly_threshold = float(os.getenv('ANOMALY_THRESHOLD', 0.8))
        self.health_check_interval = int(os.getenv('HEALTH_CHECK_INTERVAL', 300))  # 5 minutes
    
    def record_health_metric(self, user_id, metric_type, value, unit, source='manual'):
        """Record a health metric for a user"""
        try:
            metric = HealthMetric(
                user_id=user_id,
                metric_type=metric_type,
                value=float(value),
                unit=unit,
                source=source
            )
            db.session.add(metric)
            db.session.commit()
            
            # Check for anomalies
            self.check_health_anomaly(user_id, metric_type, value)
            
            return metric.id
        except Exception as e:
            print(f"Error recording health metric: {e}")
            return None
    
    def get_health_metrics(self, user_id, metric_type=None, days=7):
        """Get health metrics for a user"""
        try:
            query = HealthMetric.query.filter_by(user_id=user_id)
            
            if metric_type:
                query = query.filter_by(metric_type=metric_type)
            
            # Filter by date range
            start_date = datetime.now() - timedelta(days=days)
            query = query.filter(HealthMetric.recorded_at >= start_date)
            
            return query.order_by(HealthMetric.recorded_at.desc()).all()
        except Exception as e:
            print(f"Error getting health metrics: {e}")
            return []
    
    def check_health_anomaly(self, user_id, metric_type, current_value):
        """Check if current health metric indicates an anomaly"""
        try:
            # Get historical data for baseline
            historical_data = self.get_health_metrics(user_id, metric_type, days=30)
            
            if len(historical_data) < 5:  # Need at least 5 data points
                return False
            
            values = [metric.value for metric in historical_data]
            mean_value = np.mean(values)
            std_value = np.std(values)
            
            # Check for anomaly using z-score
            if std_value > 0:
                z_score = abs((current_value - mean_value) / std_value)
                
                # Define thresholds for different metrics
                thresholds = {
                    'heart_rate': 2.0,
                    'blood_pressure_systolic': 1.8,
                    'blood_pressure_diastolic': 1.8,
                    'temperature': 1.5,
                    'weight': 2.5,
                    'sleep_hours': 2.0,
                    'steps': 2.0
                }
                
                threshold = thresholds.get(metric_type, 2.0)
                
                if z_score > threshold:
                    self.trigger_health_alert(user_id, metric_type, current_value, mean_value, z_score)
                    return True
            
            return False
        except Exception as e:
            print(f"Error checking health anomaly: {e}")
            return False
    
    def trigger_health_alert(self, user_id, metric_type, current_value, baseline, z_score):
        """Trigger health anomaly alert"""
        try:
            from .emergency import EmergencyHandler
            
            emergency_handler = EmergencyHandler()
            
            severity = 'high' if z_score > 3.0 else 'medium'
            description = f"{metric_type}: {current_value} (baseline: {baseline:.1f}, z-score: {z_score:.2f})"
            
            emergency_handler.trigger_alert(
                user_id,
                'health_anomaly',
                severity,
                description
            )
            
            # Log the health anomaly
            activity = ActivityLog(
                user_id=user_id,
                activity_type='health_anomaly',
                description=description,
                confidence_score=min(z_score / 3.0, 1.0)
            )
            db.session.add(activity)
            db.session.commit()
            
        except Exception as e:
            print(f"Error triggering health alert: {e}")
    
    def generate_wellness_report(self, user_id, report_date=None):
        """Generate daily wellness report"""
        try:
            if report_date is None:
                report_date = date.today()
            
            # Calculate scores for different aspects
            activity_score = self.calculate_activity_score(user_id, report_date)
            sleep_score = self.calculate_sleep_score(user_id, report_date)
            medication_score = self.calculate_medication_compliance(user_id, report_date)
            social_score = self.calculate_social_interaction_score(user_id, report_date)
            
            # Calculate overall wellness score
            overall_score = (activity_score + sleep_score + medication_score + social_score) / 4
            
            # Create wellness report
            report = WellnessReport(
                user_id=user_id,
                date=report_date,
                overall_score=overall_score,
                activity_score=activity_score,
                sleep_score=sleep_score,
                medication_compliance=medication_score,
                social_interaction_score=social_score,
                notes=self.generate_wellness_notes(overall_score, activity_score, sleep_score, medication_score, social_score)
            )
            
            db.session.add(report)
            db.session.commit()
            
            return report
        except Exception as e:
            print(f"Error generating wellness report: {e}")
            return None
    
    def calculate_activity_score(self, user_id, target_date):
        """Calculate activity score for the day"""
        try:
            # Get activity metrics for the day
            start_datetime = datetime.combine(target_date, datetime.min.time())
            end_datetime = start_datetime + timedelta(days=1)
            
            # Get steps data
            steps_data = HealthMetric.query.filter(
                HealthMetric.user_id == user_id,
                HealthMetric.metric_type == 'steps',
                HealthMetric.recorded_at >= start_datetime,
                HealthMetric.recorded_at < end_datetime
            ).all()
            
            if steps_data:
                daily_steps = sum(metric.value for metric in steps_data)
                # Score based on steps (0-100, target: 5000+ steps)
                activity_score = min(daily_steps / 5000 * 100, 100)
            else:
                # Check activity logs as backup
                activity_logs = ActivityLog.query.filter(
                    ActivityLog.user_id == user_id,
                    ActivityLog.activity_type.in_(['movement', 'exercise']),
                    ActivityLog.timestamp >= start_datetime,
                    ActivityLog.timestamp < end_datetime
                ).count()
                
                # Basic score based on activity logs
                activity_score = min(activity_logs * 10, 100)
            
            return max(activity_score, 20)  # Minimum score of 20
        except Exception as e:
            print(f"Error calculating activity score: {e}")
            return 50  # Default neutral score
    
    def calculate_sleep_score(self, user_id, target_date):
        """Calculate sleep score for the night before"""
        try:
            # Get sleep data from the previous night
            night_start = datetime.combine(target_date - timedelta(days=1), datetime.min.time().replace(hour=20))
            night_end = datetime.combine(target_date, datetime.min.time().replace(hour=10))
            
            sleep_data = HealthMetric.query.filter(
                HealthMetric.user_id == user_id,
                HealthMetric.metric_type == 'sleep_hours',
                HealthMetric.recorded_at >= night_start,
                HealthMetric.recorded_at < night_end
            ).first()
            
            if sleep_data:
                sleep_hours = sleep_data.value
                # Score based on sleep hours (optimal: 7-9 hours)
                if 7 <= sleep_hours <= 9:
                    sleep_score = 100
                elif 6 <= sleep_hours < 7 or 9 < sleep_hours <= 10:
                    sleep_score = 80
                elif 5 <= sleep_hours < 6 or 10 < sleep_hours <= 11:
                    sleep_score = 60
                else:
                    sleep_score = 40
            else:
                # Default score if no sleep data
                sleep_score = 70
            
            return sleep_score
        except Exception as e:
            print(f"Error calculating sleep score: {e}")
            return 70  # Default score
    
    def calculate_medication_compliance(self, user_id, target_date):
        """Calculate medication compliance score"""
        try:
            # Get medication reminders for the day
            med_reminders = Reminder.query.filter_by(
                user_id=user_id,
                reminder_type='medication',
                is_active=True
            ).all()
            
            if not med_reminders:
                return 100  # Perfect score if no medications
            
            taken_count = 0
            total_count = len(med_reminders)
            
            start_datetime = datetime.combine(target_date, datetime.min.time())
            end_datetime = start_datetime + timedelta(days=1)
            
            for reminder in med_reminders:
                # Check if medication was taken
                taken_log = ActivityLog.query.filter(
                    ActivityLog.user_id == user_id,
                    ActivityLog.activity_type == 'medication_taken',
                    ActivityLog.timestamp >= start_datetime,
                    ActivityLog.timestamp < end_datetime,
                    ActivityLog.description.contains(reminder.title)
                ).first()
                
                if taken_log:
                    taken_count += 1
            
            compliance_score = (taken_count / total_count) * 100
            return compliance_score
        except Exception as e:
            print(f"Error calculating medication compliance: {e}")
            return 80  # Default score
    
    def calculate_social_interaction_score(self, user_id, target_date):
        """Calculate social interaction score"""
        try:
            start_datetime = datetime.combine(target_date, datetime.min.time())
            end_datetime = start_datetime + timedelta(days=1)
            
            # Count voice interactions
            voice_interactions = ActivityLog.query.filter(
                ActivityLog.user_id == user_id,
                ActivityLog.activity_type == 'voice_interaction',
                ActivityLog.timestamp >= start_datetime,
                ActivityLog.timestamp < end_datetime
            ).count()
            
            # Count other social activities (calls, messages, etc.)
            social_activities = ActivityLog.query.filter(
                ActivityLog.user_id == user_id,
                ActivityLog.activity_type.in_(['phone_call', 'message_sent', 'video_call']),
                ActivityLog.timestamp >= start_datetime,
                ActivityLog.timestamp < end_datetime
            ).count()
            
            total_interactions = voice_interactions + social_activities
            
            # Score based on interactions (optimal: 5+ per day)
            social_score = min((total_interactions / 5) * 100, 100)
            return max(social_score, 30)  # Minimum score of 30
        except Exception as e:
            print(f"Error calculating social interaction score: {e}")
            return 60  # Default score
    
    def generate_wellness_notes(self, overall, activity, sleep, medication, social):
        """Generate personalized wellness notes"""
        notes = []
        
        if overall >= 80:
            notes.append("🌟 Excellent overall wellness today!")
        elif overall >= 60:
            notes.append("👍 Good wellness levels maintained.")
        else:
            notes.append("⚠️ Wellness levels could be improved.")
        
        if activity < 50:
            notes.append("💪 Consider increasing physical activity.")
        elif activity >= 80:
            notes.append("🏃 Great job staying active!")
        
        if sleep < 60:
            notes.append("😴 Focus on getting better sleep tonight.")
        elif sleep >= 80:
            notes.append("💤 Well-rested and ready for the day!")
        
        if medication < 80:
            notes.append("💊 Remember to take medications as scheduled.")
        elif medication == 100:
            notes.append("✅ Perfect medication compliance!")
        
        if social < 50:
            notes.append("📞 Consider reaching out to family or friends.")
        elif social >= 80:
            notes.append("👥 Great social engagement today!")
        
        return " ".join(notes)
    
    def get_wellness_trend(self, user_id, days=7):
        """Get wellness trend over time"""
        try:
            end_date = date.today()
            start_date = end_date - timedelta(days=days-1)
            
            reports = WellnessReport.query.filter(
                WellnessReport.user_id == user_id,
                WellnessReport.date >= start_date,
                WellnessReport.date <= end_date
            ).order_by(WellnessReport.date).all()
            
            if not reports:
                return None
            
            # Calculate trend
            scores = [report.overall_score for report in reports]
            if len(scores) > 1:
                trend = (scores[-1] - scores[0]) / len(scores)
                trend_direction = "improving" if trend > 1 else "declining" if trend < -1 else "stable"
            else:
                trend_direction = "stable"
            
            return {
                'reports': reports,
                'trend_direction': trend_direction,
                'average_score': np.mean(scores),
                'latest_score': scores[-1] if scores else 0
            }
        except Exception as e:
            print(f"Error getting wellness trend: {e}")
            return None
    
    def simulate_health_data(self, user_id):
        """Simulate health data for demo purposes"""
        try:
            current_time = datetime.now()
            
            # Simulate various health metrics
            metrics = [
                ('heart_rate', random.randint(60, 100), 'bpm'),
                ('steps', random.randint(2000, 8000), 'count'),
                ('sleep_hours', random.uniform(6, 9), 'hours'),
                ('weight', random.uniform(60, 90), 'kg'),
                ('temperature', random.uniform(36.0, 37.5), 'celsius')
            ]
            
            for metric_type, value, unit in metrics:
                # Add some random variation
                if metric_type == 'temperature' and random.random() < 0.1:  # 10% chance of fever
                    value = random.uniform(37.8, 39.0)
                elif metric_type == 'heart_rate' and random.random() < 0.05:  # 5% chance of anomaly
                    value = random.choice([random.randint(40, 55), random.randint(110, 140)])
                
                self.record_health_metric(user_id, metric_type, value, unit, 'sensor')
            
            # Log some activity
            activities = ['movement', 'voice_interaction', 'medication_taken']
            for activity in activities:
                if random.random() < 0.7:  # 70% chance of each activity
                    activity_log = ActivityLog(
                        user_id=user_id,
                        activity_type=activity,
                        description=f'Simulated {activity}',
                        confidence_score=random.uniform(0.7, 1.0)
                    )
                    db.session.add(activity_log)
            
            db.session.commit()
            return True
        except Exception as e:
            print(f"Error simulating health data: {e}")
            return False
    
    def get_health_dashboard_data(self, user_id):
        """Get comprehensive health data for dashboard"""
        try:
            # Get recent metrics
            recent_metrics = {}
            metric_types = ['heart_rate', 'steps', 'sleep_hours', 'weight', 'temperature']
            
            for metric_type in metric_types:
                metrics = self.get_health_metrics(user_id, metric_type, days=1)
                if metrics:
                    recent_metrics[metric_type] = {
                        'value': metrics[0].value,
                        'unit': metrics[0].unit,
                        'timestamp': metrics[0].recorded_at.strftime('%H:%M')
                    }
            
            # Get wellness trend
            wellness_trend = self.get_wellness_trend(user_id, days=7)
            
            # Get today's wellness report or generate one
            today_report = WellnessReport.query.filter_by(
                user_id=user_id,
                date=date.today()
            ).first()
            
            if not today_report:
                today_report = self.generate_wellness_report(user_id)
            
            return {
                'recent_metrics': recent_metrics,
                'wellness_trend': wellness_trend,
                'today_report': today_report,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            print(f"Error getting health dashboard data: {e}")
            return None
