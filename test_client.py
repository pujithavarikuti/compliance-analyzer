"""
Test client for the Document Compliance Analyzer API
"""

import requests
import json
import os
from pathlib import Path

class ComplianceTestClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def test_health(self):
        """Test the health endpoint"""
        try:
            response = requests.get(f"{self.base_url}/health")
            print(f"Health Check: {response.status_code}")
            print(f"Response: {response.json()}")
            return response.status_code == 200
        except Exception as e:
            print(f"Health check failed: {e}")
            return False
    
    def test_upload_analysis(self, gov_doc_path, comp_doc_path):
        """Test document upload and analysis"""
        try:
            # Check if files exist
            if not os.path.exists(gov_doc_path):
                print(f"Government document not found: {gov_doc_path}")
                return False
            
            if not os.path.exists(comp_doc_path):
                print(f"Company document not found: {comp_doc_path}")
                return False
            
            # Prepare files for upload
            files = {
                'government_doc': (
                    os.path.basename(gov_doc_path),
                    open(gov_doc_path, 'rb'),
                    'application/octet-stream'
                ),
                'company_doc': (
                    os.path.basename(comp_doc_path),
                    open(comp_doc_path, 'rb'),
                    'application/octet-stream'
                )
            }
            
            print("Uploading documents for analysis...")
            print(f"Government doc: {gov_doc_path}")
            print(f"Company doc: {comp_doc_path}")
            
            # Make the request
            response = requests.post(f"{self.base_url}/upload", files=files)
            
            # Close files
            files['government_doc'][1].close()
            files['company_doc'][1].close()
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                self.print_analysis_results(result)
                return True
            else:
                print(f"Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"Upload test failed: {e}")
            return False
    
    def print_analysis_results(self, result):
        """Pretty print the analysis results"""
        print("\n" + "="*60)
        print("COMPLIANCE ANALYSIS RESULTS")
        print("="*60)
        
        print(f"Overall Compliance Score: {result['compliance_percentage']:.1f}%")
        print(f"Semantic Similarity: {result['semantic_similarity']:.1f}%")
        
        print(f"\nDocument Information:")
        doc_info = result['document_info']
        print(f"  Government Document: {doc_info['government_document']}")
        print(f"  Company Document: {doc_info['company_document']}")
        print(f"  Total Requirements Found: {doc_info['total_requirements_found']}")
        
        print(f"\nAnalysis Summary:")
        print(f"  {result['analysis_summary']}")
        
        print(f"\nCompliant Points ({len(result['compliant_points'])}):")
        for i, point in enumerate(result['compliant_points'][:3], 1):
            print(f"  {i}. {point['requirement']}")
            print(f"     → {point['explanation']}")
        
        if len(result['compliant_points']) > 3:
            print(f"     ... and {len(result['compliant_points']) - 3} more")
        
        print(f"\nNon-Compliant Points ({len(result['non_compliant_points'])}):")
        for i, point in enumerate(result['non_compliant_points'][:3], 1):
            print(f"  {i}. {point['requirement']}")
            print(f"     → {point['explanation']}")
        
        if len(result['non_compliant_points']) > 3:
            print(f"     ... and {len(result['non_compliant_points']) - 3} more")
        
        if result['partially_compliant_points']:
            print(f"\nPartially Compliant Points ({len(result['partially_compliant_points'])}):")
            for i, point in enumerate(result['partially_compliant_points'][:2], 1):
                print(f"  {i}. {point['requirement']}")
                print(f"     → {point['explanation']}")
        
        print(f"\nRecommendations:")
        for i, rec in enumerate(result['recommendations'][:3], 1):
            print(f"  {i}. {rec}")
        
        print("="*60)
    
    def create_sample_documents(self):
        """Create sample documents for testing"""
        
        # Sample government regulation
        gov_content = """
GOVERNMENT REGULATION XYZ-2024
Data Protection and Privacy Requirements

Section 1: Data Collection Requirements
1.1 Companies must obtain explicit consent before collecting personal data
1.2 Data collection purposes must be clearly stated to users
1.3 Companies shall implement data minimization principles

Section 2: Data Storage and Security
2.1 Personal data must be encrypted during storage and transmission
2.2 Access controls must be implemented with role-based permissions
2.3 Data retention periods must not exceed 7 years unless legally required
2.4 Regular security audits must be conducted annually

Section 3: User Rights
3.1 Users must be able to access their personal data upon request
3.2 Users must be able to delete their personal data
3.3 Data portability must be provided in machine-readable format

Section 4: Incident Response
4.1 Data breaches must be reported within 72 hours
4.2 Affected users must be notified within 30 days
4.3 Incident response procedures must be documented and tested

Section 5: Compliance Monitoring
5.1 Annual compliance assessments are mandatory
5.2 Staff training on data protection must be conducted quarterly
5.3 Compliance documentation must be maintained for audit purposes
        """
        
        # Sample company policy
        company_content = """
ACME CORPORATION DATA PRIVACY POLICY
Effective Date: January 2024

1. Data Collection
We collect personal information when users register for our services.
Users are informed about data collection through our privacy notice.
We only collect data necessary for service provision.

2. Data Security
All personal data is encrypted using AES-256 encryption.
We implement multi-factor authentication for system access.
Data is stored securely in our certified data centers.
We conduct security reviews every 6 months.

3. User Access Rights
Users can request access to their personal data by contacting support.
We provide data in PDF format upon request.
Account deletion is available through user settings.

4. Data Retention
We retain user data for 5 years after account closure.
Marketing data is deleted after 2 years of inactivity.

5. Incident Management
We have established procedures for handling security incidents.
Our security team monitors systems 24/7.
We maintain incident logs for review.

6. Training and Compliance
All employees receive privacy training during onboarding.
We review our policies annually.
        """
        
        # Create sample files
        os.makedirs("sample_docs", exist_ok=True)
        
        with open("sample_docs/government_regulation.txt", "w") as f:
            f.write(gov_content)
        
        with open("sample_docs/company_policy.txt", "w") as f:
            f.write(company_content)
        
        print("Sample documents created in 'sample_docs/' directory")
        return "sample_docs/government_regulation.txt", "sample_docs/company_policy.txt"

def main():
    """Main test function"""
    client = ComplianceTestClient()
    
    print("Document Compliance Analyzer - Test Client")
    print("=" * 50)
    
    # Test health endpoint
    if not client.test_health():
        print("Server is not running. Please start the server first:")
        print("uvicorn main:app --reload")
        return
    
    print("\nServer is running!")
    
    # Create sample documents
    gov_doc, comp_doc = client.create_sample_documents()
    
    # Test analysis
    print("\nTesting document analysis...")
    success = client.test_upload_analysis(gov_doc, comp_doc)
    
    if success:
        print("\n✅ Test completed successfully!")
    else:
        print("\n❌ Test failed!")

if __name__ == "__main__":
    main()
