"""
MRV (Monitoring, Reporting, Verification) Workflow System
Manages the complete pipeline: Monitoring → Reporting → Verification
Supports role-based workflow: Company → Auditor → Admin
"""

import json
import os
from datetime import datetime
import hashlib


class MRVWorkflow:
    """Manages MRV workflow with role-based access"""

    ROLES = ['company', 'auditor', 'admin']
    STATUSES = ['pending', 'submitted', 'under_review', 'verified', 'approved', 'rejected']

    def __init__(self):
        self.data_file = 'data/mrv_records.json'
        self.ensure_data_file()

    def ensure_data_file(self):
        """Ensure MRV data file exists"""
        if not os.path.exists(self.data_file):
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            with open(self.data_file, 'w') as f:
                json.dump([], f)

    def create_monitoring_record(self, company_data):
        """
        Step 1: Company uploads monitoring data

        Args:
            company_data: {
                'company_name': str,
                'company_id': str,
                'emission_data': {...},
                'monitoring_period': str,
                'uploaded_by': str
            }
        """
        record_id = self._generate_record_id(company_data['company_name'])

        record = {
            'record_id': record_id,
            'company_name': company_data['company_name'],
            'company_id': company_data.get('company_id', ''),
            'emission_amount': company_data['emission_data']['carbon_emission'],
            'activity_type': company_data['emission_data'].get('activity_type', 'General'),
            'location': company_data['emission_data'].get('location', ''),
            'supporting_data': company_data['emission_data'].get('supporting_data', ''),
            'monitoring_period': company_data.get('monitoring_period', 'Monthly'),
            'status': 'submitted',
            'workflow_stage': 'monitoring',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'uploaded_by': company_data.get('uploaded_by', company_data['company_name']),
            'auditor_assigned': None,
            'auditor_notes': '',
            'verification_status': 'pending',
            'admin_approved': False,
            'credits_issued': 0,
            'workflow_history': [
                {
                    'stage': 'monitoring',
                    'status': 'submitted',
                    'timestamp': datetime.now().isoformat(),
                    'actor': company_data.get('uploaded_by', company_data['company_name']),
                    'action': 'Data uploaded by company'
                }
            ]
        }

        # Save record
        records = self._load_records()
        records.append(record)
        self._save_records(records)

        return {
            'success': True,
            'record_id': record_id,
            'status': 'submitted',
            'message': 'Monitoring data submitted successfully. Awaiting auditor assignment.'
        }

    def assign_auditor(self, record_id, auditor_name, assigned_by='admin'):
        """
        Admin assigns auditor to review the record
        """
        records = self._load_records()
        record = self._find_record(records, record_id)

        if not record:
            return {'success': False, 'message': 'Record not found'}

        record['auditor_assigned'] = auditor_name
        record['status'] = 'under_review'
        record['workflow_stage'] = 'reporting'
        record['updated_at'] = datetime.now().isoformat()

        record['workflow_history'].append({
            'stage': 'reporting',
            'status': 'under_review',
            'timestamp': datetime.now().isoformat(),
            'actor': assigned_by,
            'action': f'Auditor {auditor_name} assigned for verification'
        })

        self._save_records(records)

        return {
            'success': True,
            'message': f'Auditor {auditor_name} assigned successfully'
        }

    def auditor_verify(self, record_id, auditor_name, verification_data):
        """
        Step 2: Auditor verifies the emission data

        Args:
            verification_data: {
                'verified': bool,
                'notes': str,
                'adjustments': {...},
                'confidence_level': str  # 'high', 'medium', 'low'
            }
        """
        records = self._load_records()
        record = self._find_record(records, record_id)

        if not record:
            return {'success': False, 'message': 'Record not found'}

        # DEMO MODE: Allow any auditor to verify any record
        # In production, uncomment the line below to enforce assignment
        # if record.get('auditor_assigned') and record['auditor_assigned'] != auditor_name:
        #     return {'success': False, 'message': 'You are not assigned to this record'}

        # Auto-assign auditor if not already assigned
        if not record.get('auditor_assigned'):
            record['auditor_assigned'] = auditor_name

        # Update verification
        is_verified = verification_data.get('verified', False)

        record['verification_status'] = 'verified' if is_verified else 'rejected'
        record['status'] = 'verified' if is_verified else 'rejected'
        record['workflow_stage'] = 'verification'
        record['auditor_notes'] = verification_data.get('notes', '')
        record['confidence_level'] = verification_data.get('confidence_level', 'medium')
        record['updated_at'] = datetime.now().isoformat()

        # Apply adjustments if any
        if 'adjustments' in verification_data and verification_data['adjustments']:
            record['adjusted_emission'] = verification_data['adjustments'].get('emission_amount')

        record['workflow_history'].append({
            'stage': 'verification',
            'status': record['verification_status'],
            'timestamp': datetime.now().isoformat(),
            'actor': auditor_name,
            'action': f"Auditor {'verified' if is_verified else 'rejected'} the data",
            'notes': verification_data.get('notes', '')
        })

        self._save_records(records)

        return {
            'success': True,
            'verified': is_verified,
            'message': f"Data {'verified' if is_verified else 'rejected'} by auditor"
        }

    def admin_approve_and_issue_credits(self, record_id, admin_name, approval_data):
        """
        Step 3: Admin approves and issues carbon credits

        Args:
            approval_data: {
                'approved': bool,
                'credits_to_issue': float,
                'notes': str
            }
        """
        records = self._load_records()
        record = self._find_record(records, record_id)

        if not record:
            return {'success': False, 'message': 'Record not found'}

        if record['verification_status'] != 'verified':
            return {'success': False, 'message': 'Record must be verified before approval'}

        is_approved = approval_data.get('approved', False)
        credits = approval_data.get('credits_to_issue', 0)

        record['admin_approved'] = is_approved
        record['status'] = 'approved' if is_approved else 'rejected'
        record['workflow_stage'] = 'completed'
        record['credits_issued'] = credits if is_approved else 0
        record['updated_at'] = datetime.now().isoformat()

        record['workflow_history'].append({
            'stage': 'approval',
            'status': record['status'],
            'timestamp': datetime.now().isoformat(),
            'actor': admin_name,
            'action': f"Admin {'approved' if is_approved else 'rejected'} and issued {credits} credits",
            'notes': approval_data.get('notes', '')
        })

        self._save_records(records)

        return {
            'success': True,
            'approved': is_approved,
            'credits_issued': credits,
            'message': f"Record {'approved' if is_approved else 'rejected'}. {credits} credits issued."
        }

    def get_records_by_role(self, role, user_name=None):
        """Get records filtered by role"""
        records = self._load_records()

        if role == 'company':
            # Company sees only their records
            return [r for r in records if r['company_name'] == user_name or r['uploaded_by'] == user_name]

        elif role == 'auditor':
            # Auditor sees assigned records
            return [r for r in records if r.get('auditor_assigned') == user_name]

        elif role == 'admin':
            # Admin sees all records
            return records

        return []

    def get_dashboard_stats(self, role='admin', user_name=None):
        """Get statistics for dashboard"""
        records = self.get_records_by_role(role, user_name)

        total_records = len(records)
        pending_review = len([r for r in records if r['status'] in ['submitted', 'under_review']])
        verified = len([r for r in records if r['verification_status'] == 'verified'])
        approved = len([r for r in records if r['admin_approved']])
        total_credits = sum(r['credits_issued'] for r in records)
        total_emissions = sum(r['emission_amount'] for r in records)

        return {
            'total_records': total_records,
            'pending_review': pending_review,
            'verified': verified,
            'approved': approved,
            'rejected': total_records - approved if approved < total_records else 0,
            'total_credits_issued': total_credits,
            'total_emissions': total_emissions,
            'records': records[-10:]  # Latest 10 records
        }

    def _generate_record_id(self, company_name):
        """Generate unique record ID"""
        timestamp = datetime.now().isoformat()
        unique_string = f"{company_name}_{timestamp}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:12].upper()

    def _load_records(self):
        """Load all records from file"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except:
            return []

    def _save_records(self, records):
        """Save records to file"""
        with open(self.data_file, 'w') as f:
            json.dump(records, f, indent=2)

    def _find_record(self, records, record_id):
        """Find record by ID"""
        for record in records:
            if record['record_id'] == record_id:
                return record
        return None


# Singleton instance
mrv_workflow = MRVWorkflow()

