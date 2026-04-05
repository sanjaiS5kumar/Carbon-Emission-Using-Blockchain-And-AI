"""
Notification Service for Compliance Alerts
Sends email/SMS alerts for:
- Emission threshold exceeded
- Credit shortage warnings
- Verification deadlines
- Compliance alerts
"""

import json
import os
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib


class NotificationService:
    """Manages notifications and compliance alerts"""

    def __init__(self):
        self.alerts_file = 'data/alerts.json'
        self.ensure_alerts_file()

        # Email configuration (from environment variables)
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_sender = os.getenv('EMAIL_SENDER', '')
        self.email_password = os.getenv('EMAIL_PASSWORD', '')

        # Alert thresholds
        self.emission_threshold = 5000  # kg CO2
        self.credit_shortage_threshold = 10  # credits

    def ensure_alerts_file(self):
        """Ensure alerts file exists"""
        if not os.path.exists(self.alerts_file):
            os.makedirs(os.path.dirname(self.alerts_file), exist_ok=True)
            with open(self.alerts_file, 'w') as f:
                json.dump([], f)

    def check_emission_threshold(self, company_name, current_emission, previous_emission=None):
        """
        Check if emission exceeds threshold
        Alert if increase > 20% or absolute value > threshold
        """
        alerts = []

        # Check absolute threshold
        if current_emission > self.emission_threshold:
            alert = self.create_alert(
                alert_type='emission_threshold',
                severity='high',
                company_name=company_name,
                title='High Emission Alert',
                message=f'Current emission ({current_emission:.2f} kg CO₂) exceeds threshold ({self.emission_threshold} kg CO₂)',
                recommendations=[
                    'Review emission sources immediately',
                    'Implement reduction measures',
                    'Consider carbon offset projects'
                ]
            )
            alerts.append(alert)

        # Check percentage increase
        if previous_emission and previous_emission > 0:
            increase_pct = ((current_emission - previous_emission) / previous_emission) * 100

            if increase_pct > 20:
                alert = self.create_alert(
                    alert_type='emission_spike',
                    severity='medium',
                    company_name=company_name,
                    title='Emission Spike Detected',
                    message=f'Emission increased by {increase_pct:.1f}% compared to previous period',
                    recommendations=[
                        'Investigate cause of increase',
                        'Check for equipment malfunction',
                        'Review recent operational changes'
                    ]
                )
                alerts.append(alert)

        return alerts

    def check_credit_shortage(self, company_name, current_credits, required_credits):
        """Check if company has sufficient credits"""
        if current_credits < required_credits:
            shortage = required_credits - current_credits

            alert = self.create_alert(
                alert_type='credit_shortage',
                severity='high' if shortage > self.credit_shortage_threshold else 'medium',
                company_name=company_name,
                title='Carbon Credit Shortage',
                message=f'Shortage of {shortage:.2f} carbon credits. Required: {required_credits:.2f}, Current: {current_credits:.2f}',
                recommendations=[
                    'Purchase additional carbon credits',
                    'Invest in blue carbon offset projects',
                    'Implement emission reduction strategies'
                ]
            )

            return [alert]

        return []

    def check_verification_deadline(self, company_name, last_verification_date, deadline_days=30):
        """Check if verification is due"""
        if not last_verification_date:
            return []

        last_date = datetime.fromisoformat(last_verification_date)
        days_since = (datetime.now() - last_date).days

        if days_since >= deadline_days - 7:  # 7 days before deadline
            alert = self.create_alert(
                alert_type='verification_deadline',
                severity='medium' if days_since < deadline_days else 'high',
                company_name=company_name,
                title='Verification Deadline Approaching',
                message=f'Last verification was {days_since} days ago. Deadline: {deadline_days} days',
                recommendations=[
                    'Schedule verification audit',
                    'Prepare required documentation',
                    'Contact assigned auditor'
                ]
            )

            return [alert]

        return []

    def check_compliance(self, company_name, emission_amount, credits_available):
        """Check overall compliance status"""
        required_credits = emission_amount / 1000  # 1 credit per ton
        compliance_ratio = (credits_available / required_credits * 100) if required_credits > 0 else 100

        if compliance_ratio < 80:
            alert = self.create_alert(
                alert_type='compliance_warning',
                severity='high' if compliance_ratio < 50 else 'medium',
                company_name=company_name,
                title='Compliance Alert',
                message=f'Compliance ratio: {compliance_ratio:.1f}%. Need more carbon credits to maintain compliance.',
                recommendations=[
                    'Immediate action required to maintain compliance',
                    'Acquire carbon credits',
                    'Reduce emissions',
                    'Document mitigation efforts'
                ]
            )

            return [alert]

        return []

    def create_alert(self, alert_type, severity, company_name, title, message, recommendations):
        """Create a new alert"""
        alert = {
            'alert_id': self._generate_alert_id(),
            'type': alert_type,
            'severity': severity,
            'company_name': company_name,
            'title': title,
            'message': message,
            'recommendations': recommendations,
            'created_at': datetime.now().isoformat(),
            'read': False,
            'resolved': False
        }

        # Save alert
        alerts = self._load_alerts()
        alerts.append(alert)
        self._save_alerts(alerts)

        return alert

    def get_alerts(self, company_name=None, unread_only=False):
        """Get alerts for a company"""
        alerts = self._load_alerts()

        # Filter by company
        if company_name:
            alerts = [a for a in alerts if a['company_name'] == company_name]

        # Filter unread
        if unread_only:
            alerts = [a for a in alerts if not a['read']]

        # Sort by created date (newest first)
        alerts.sort(key=lambda x: x['created_at'], reverse=True)

        return alerts

    def mark_alert_read(self, alert_id):
        """Mark alert as read"""
        alerts = self._load_alerts()
        for alert in alerts:
            if alert['alert_id'] == alert_id:
                alert['read'] = True
                break
        self._save_alerts(alerts)

    def send_email_alert(self, recipient_email, alert):
        """
        Send email notification
        Note: Requires SMTP configuration in .env file
        """
        if not self.email_sender or not self.email_password:
            print("[INFO] Email not configured. Alert saved locally.")
            return False

        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"[{alert['severity'].upper()}] {alert['title']}"
            msg['From'] = self.email_sender
            msg['To'] = recipient_email

            # Create HTML content
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif;">
                <div style="background: #f44336; color: white; padding: 20px; border-radius: 8px;">
                  <h2>🚨 {alert['title']}</h2>
                  <p><strong>Severity:</strong> {alert['severity'].upper()}</p>
                </div>
                
                <div style="padding: 20px;">
                  <p><strong>Company:</strong> {alert['company_name']}</p>
                  <p><strong>Message:</strong> {alert['message']}</p>
                  
                  <h3>Recommendations:</h3>
                  <ul>
                    {''.join(f'<li>{rec}</li>' for rec in alert['recommendations'])}
                  </ul>
                  
                  <p style="color: #666; margin-top: 30px;">
                    Generated by Blue Carbon Registry MRV System<br>
                    {alert['created_at']}
                  </p>
                </div>
              </body>
            </html>
            """

            msg.attach(MIMEText(html, 'html'))

            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_sender, self.email_password)
                server.send_message(msg)

            print(f"[OK] Email alert sent to {recipient_email}")
            return True

        except Exception as e:
            print(f"[WARNING] Email send failed: {e}")
            return False

    def send_sms_alert(self, phone_number, alert):
        """
        Send SMS alert (placeholder - requires SMS service integration)
        In production, integrate with Twilio, AWS SNS, or similar service
        """
        print(f"[INFO] SMS alert would be sent to {phone_number}")
        print(f"      Message: {alert['title']} - {alert['message']}")

        # Placeholder for SMS integration
        # Example with Twilio:
        # from twilio.rest import Client
        # client = Client(account_sid, auth_token)
        # message = client.messages.create(
        #     body=f"{alert['title']}: {alert['message']}",
        #     from_=twilio_number,
        #     to=phone_number
        # )

        return True

    def configure_company(self, company_name, settings):
        """
        Configure notification settings for a company
        settings should include: email, phone, thresholds
        """
        config_file = 'data/notification_config.json'

        # Load existing config
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
        else:
            config = {}

        # Update company settings
        config[company_name] = {
            'email': settings.get('email', ''),
            'phone': settings.get('phone', ''),
            'thresholds': settings.get('thresholds', {
                'emission_increase': 10,
                'credit_shortage': 50
            }),
            'notification_types': settings.get('notification_types', ['email', 'sms']),
            'updated_at': datetime.now().isoformat()
        }

        # Save config
        os.makedirs('data', exist_ok=True)
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)

        return config[company_name]

    def get_company_config(self, company_name):
        """Get notification configuration for a company"""
        config_file = 'data/notification_config.json'

        if not os.path.exists(config_file):
            return None

        with open(config_file, 'r') as f:
            config = json.load(f)

        return config.get(company_name)

    def send_alert(self, company_name, alert_type, message):
        """
        Send alert notification via configured channels
        """
        # Get company configuration
        config = self.get_company_config(company_name)

        # Create alert
        alert = self.create_alert(
            alert_type=alert_type,
            severity='high' if alert_type in ['emission_spike', 'credit_shortage'] else 'medium',
            company_name=company_name,
            title=self._get_alert_title(alert_type),
            message=message,
            recommendations=self._get_recommendations(alert_type)
        )

        # Send via configured channels
        results = {
            'alert_id': alert['alert_id'],
            'email_sent': False,
            'sms_sent': False
        }

        if config:
            # Send email
            if 'email' in config.get('notification_types', []) and config.get('email'):
                results['email_sent'] = self.send_email_alert(config['email'], alert)

            # Send SMS
            if 'sms' in config.get('notification_types', []) and config.get('phone'):
                results['sms_sent'] = self.send_sms_alert(config['phone'], alert)

        return results

    def _get_alert_title(self, alert_type):
        """Get title for alert type"""
        titles = {
            'emission_spike': 'Emission Spike Detected',
            'credit_shortage': 'Carbon Credit Shortage',
            'deadline': 'Verification Deadline Approaching',
            'compliance': 'Compliance Alert',
            'anomaly': 'Anomaly Detected'
        }
        return titles.get(alert_type, 'System Alert')

    def _get_recommendations(self, alert_type):
        """Get recommendations for alert type"""
        recommendations = {
            'emission_spike': [
                'Investigate the cause of emission increase',
                'Review recent operational changes',
                'Check equipment for malfunctions'
            ],
            'credit_shortage': [
                'Purchase additional carbon credits',
                'Invest in carbon offset projects',
                'Implement emission reduction strategies'
            ],
            'deadline': [
                'Submit required documentation',
                'Contact verifier for scheduling',
                'Prepare compliance reports'
            ],
            'compliance': [
                'Review compliance requirements',
                'Update emission records',
                'Consult with regulatory team'
            ]
        }
        return recommendations.get(alert_type, ['Review and take appropriate action'])

    def _generate_alert_id(self):
        """Generate unique alert ID"""
        import hashlib
        timestamp = datetime.now().isoformat()
        return hashlib.md5(timestamp.encode()).hexdigest()[:10].upper()

    def _load_alerts(self):
        """Load alerts from file"""
        try:
            with open(self.alerts_file, 'r') as f:
                return json.load(f)
        except:
            return []

    def _save_alerts(self, alerts):
        """Save alerts to file"""
        with open(self.alerts_file, 'w') as f:
            json.dump(alerts, f, indent=2)


# Singleton instance
notification_service = NotificationService()

