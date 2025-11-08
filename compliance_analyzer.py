from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.chains import LLMChain
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import HumanMessage, SystemMessage
import os
import json
import re
from typing import Dict, List, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class ComplianceAnalyzer:
    """Analyzes compliance between government regulations and company documents using LangChain"""
    
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        # Initialize LangChain components
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.1,
            openai_api_key=self.openai_api_key
        )
        
        # Text splitter for handling large documents
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,
            chunk_overlap=200,
            length_function=len
        )
        
        # Initialize TF-IDF vectorizer for semantic similarity
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
    
    async def analyze_compliance(
        self, 
        government_text: str, 
        company_text: str,
        gov_filename: str,
        comp_filename: str
    ) -> Dict[str, Any]:
        """
        Analyze compliance between government regulations and company documents
        
        Args:
            government_text: Text from government regulatory document
            company_text: Text from company compliance document
            gov_filename: Name of government document
            comp_filename: Name of company document
            
        Returns:
            Dictionary containing compliance analysis results
        """
        
        # Step 1: Extract requirements from government document
        requirements = await self._extract_requirements(government_text)
        
        # Step 2: Analyze company document against requirements
        compliance_analysis = await self._analyze_requirements_compliance(
            requirements, company_text
        )
        
        # Step 3: Calculate semantic similarity score
        similarity_score = self._calculate_semantic_similarity(
            government_text, company_text
        )
        
        # Step 4: Generate final compliance score
        final_score = self._calculate_final_compliance_score(
            compliance_analysis, similarity_score
        )
        
        # Step 5: Format results
        result = {
            "compliance_percentage": round(final_score, 2),
            "semantic_similarity": round(similarity_score * 100, 2),
            "compliant_points": compliance_analysis["compliant"],
            "non_compliant_points": compliance_analysis["non_compliant"],
            "partially_compliant_points": compliance_analysis["partial"],
            "analysis_summary": await self._generate_summary(
                final_score, compliance_analysis, gov_filename, comp_filename
            ),
            "recommendations": await self._generate_recommendations(
                compliance_analysis["non_compliant"]
            ),
            "document_info": {
                "government_document": gov_filename,
                "company_document": comp_filename,
                "total_requirements_found": len(requirements)
            }
        }
        
        return result
    
    async def _extract_requirements(self, government_text: str) -> List[str]:
        """Extract key requirements from government regulatory document"""
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an expert regulatory analyst. Your task is to extract specific, actionable requirements from government regulatory documents.

Extract requirements that are:
1. Specific and measurable
2. Actionable by companies
3. Compliance-related
4. Clear and unambiguous

Format each requirement as a clear, standalone statement. Focus on "must", "shall", "required", "mandatory" statements."""),
            
            HumanMessage(content=f"""Analyze this government regulatory document and extract the key compliance requirements:

{government_text[:4000]}  # Limit text to avoid token limits

Extract 10-15 of the most important requirements. Return them as a numbered list.""")
        ])
        
        response = await self.llm.agenerate([prompt.format_messages()])
        requirements_text = response.generations[0][0].text
        
        # Parse the numbered list into individual requirements
        requirements = []
        lines = requirements_text.split('\n')
        for line in lines:
            line = line.strip()
            if re.match(r'^\d+\.', line):
                requirement = re.sub(r'^\d+\.\s*', '', line)
                if requirement:
                    requirements.append(requirement)
        
        return requirements
    
    async def _analyze_requirements_compliance(
        self, 
        requirements: List[str], 
        company_text: str
    ) -> Dict[str, List[Dict[str, str]]]:
        """Analyze how well the company document addresses each requirement"""
        
        compliant = []
        non_compliant = []
        partial = []
        
        # Split company text into chunks for analysis
        company_chunks = self.text_splitter.split_text(company_text)
        company_text_sample = ' '.join(company_chunks[:3])  # Use first 3 chunks
        
        for requirement in requirements:
            prompt = ChatPromptTemplate.from_messages([
                SystemMessage(content="""You are a compliance auditor. Analyze whether a company document addresses a specific regulatory requirement.

Respond with one of three categories:
- COMPLIANT: The requirement is clearly and adequately addressed
- PARTIAL: The requirement is partially addressed but lacks some elements
- NON_COMPLIANT: The requirement is not addressed or inadequately addressed

Provide a brief explanation for your assessment."""),
                
                HumanMessage(content=f"""Requirement: {requirement}

Company Document Content:
{company_text_sample}

Assessment (COMPLIANT/PARTIAL/NON_COMPLIANT): [Your assessment]
Explanation: [Brief explanation of why this assessment was made]""")
            ])
            
            response = await self.llm.agenerate([prompt.format_messages()])
            analysis = response.generations[0][0].text
            
            # Parse the response
            if "COMPLIANT" in analysis and "NON_COMPLIANT" not in analysis:
                if "PARTIAL" in analysis:
                    partial.append({
                        "requirement": requirement,
                        "explanation": self._extract_explanation(analysis)
                    })
                else:
                    compliant.append({
                        "requirement": requirement,
                        "explanation": self._extract_explanation(analysis)
                    })
            elif "PARTIAL" in analysis:
                partial.append({
                    "requirement": requirement,
                    "explanation": self._extract_explanation(analysis)
                })
            else:
                non_compliant.append({
                    "requirement": requirement,
                    "explanation": self._extract_explanation(analysis)
                })
        
        return {
            "compliant": compliant,
            "non_compliant": non_compliant,
            "partial": partial
        }
    
    def _extract_explanation(self, analysis_text: str) -> str:
        """Extract explanation from LLM response"""
        lines = analysis_text.split('\n')
        for line in lines:
            if 'Explanation:' in line:
                return line.split('Explanation:', 1)[1].strip()
        return analysis_text.split('\n')[-1].strip()
    
    def _calculate_semantic_similarity(self, gov_text: str, comp_text: str) -> float:
        """Calculate semantic similarity between documents using TF-IDF"""
        try:
            # Prepare texts
            texts = [gov_text[:5000], comp_text[:5000]]  # Limit text size
            
            # Calculate TF-IDF vectors
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            
            # Calculate cosine similarity
            similarity_matrix = cosine_similarity(tfidf_matrix)
            similarity_score = similarity_matrix[0][1]
            
            return max(0.0, min(1.0, similarity_score))  # Ensure score is between 0 and 1
            
        except Exception as e:
            print(f"Error calculating semantic similarity: {e}")
            return 0.5  # Default similarity score
    
    def _calculate_final_compliance_score(
        self, 
        compliance_analysis: Dict[str, List[Dict[str, str]]], 
        similarity_score: float
    ) -> float:
        """Calculate final compliance percentage"""
        
        total_requirements = (
            len(compliance_analysis["compliant"]) + 
            len(compliance_analysis["partial"]) + 
            len(compliance_analysis["non_compliant"])
        )
        
        if total_requirements == 0:
            return 0.0
        
        # Weight the scores
        compliant_score = len(compliance_analysis["compliant"]) * 1.0
        partial_score = len(compliance_analysis["partial"]) * 0.5
        non_compliant_score = len(compliance_analysis["non_compliant"]) * 0.0
        
        requirement_score = (compliant_score + partial_score) / total_requirements
        
        # Combine requirement compliance (70%) with semantic similarity (30%)
        final_score = (requirement_score * 0.7) + (similarity_score * 0.3)
        
        return final_score * 100  # Convert to percentage
    
    async def _generate_summary(
        self, 
        compliance_score: float, 
        compliance_analysis: Dict[str, List[Dict[str, str]]],
        gov_filename: str,
        comp_filename: str
    ) -> str:
        """Generate a summary of the compliance analysis"""
        
        total_requirements = (
            len(compliance_analysis["compliant"]) + 
            len(compliance_analysis["partial"]) + 
            len(compliance_analysis["non_compliant"])
        )
        
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="You are a compliance expert. Generate a concise summary of a compliance analysis."),
            HumanMessage(content=f"""Generate a brief summary of this compliance analysis:

Government Document: {gov_filename}
Company Document: {comp_filename}
Overall Compliance Score: {compliance_score:.1f}%
Total Requirements Analyzed: {total_requirements}
Fully Compliant: {len(compliance_analysis["compliant"])}
Partially Compliant: {len(compliance_analysis["partial"])}
Non-Compliant: {len(compliance_analysis["non_compliant"])}

Provide a 2-3 sentence executive summary of the compliance status.""")
        ])
        
        response = await self.llm.agenerate([prompt.format_messages()])
        return response.generations[0][0].text.strip()
    
    async def _generate_recommendations(self, non_compliant_points: List[Dict[str, str]]) -> List[str]:
        """Generate recommendations for addressing non-compliant points"""
        
        if not non_compliant_points:
            return ["All requirements appear to be addressed. Continue monitoring for regulatory updates."]
        
        recommendations = []
        for point in non_compliant_points[:5]:  # Limit to top 5 recommendations
            prompt = ChatPromptTemplate.from_messages([
                SystemMessage(content="You are a compliance consultant. Provide actionable recommendations for addressing regulatory non-compliance."),
                HumanMessage(content=f"""Non-compliant requirement: {point['requirement']}
Explanation: {point['explanation']}

Provide a specific, actionable recommendation to address this compliance gap.""")
            ])
            
            response = await self.llm.agenerate([prompt.format_messages()])
            recommendation = response.generations[0][0].text.strip()
            recommendations.append(recommendation)
        
        return recommendations
