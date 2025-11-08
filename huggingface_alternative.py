"""
Alternative implementation using HuggingFace models instead of OpenAI
Uncomment and modify compliance_analyzer.py to use this if you prefer HuggingFace
"""

from langchain.llms import HuggingFacePipeline
from langchain.embeddings import HuggingFaceEmbeddings
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
import os

class HuggingFaceComplianceAnalyzer:
    """Alternative compliance analyzer using HuggingFace models"""
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {self.device}")
        
        # Initialize HuggingFace model
        model_name = "microsoft/DialoGPT-medium"  # You can change this to other models
        
        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name)
        
        # Create pipeline
        pipe = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            max_length=512,
            temperature=0.1,
            device=0 if self.device == "cuda" else -1
        )
        
        # Initialize LangChain LLM
        self.llm = HuggingFacePipeline(pipeline=pipe)
        
        # Initialize embeddings for similarity calculation
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
    
    def calculate_semantic_similarity_hf(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity using HuggingFace embeddings"""
        try:
            # Get embeddings
            emb1 = self.embeddings.embed_query(text1[:1000])  # Limit text length
            emb2 = self.embeddings.embed_query(text2[:1000])
            
            # Calculate cosine similarity
            import numpy as np
            from sklearn.metrics.pairwise import cosine_similarity
            
            similarity = cosine_similarity([emb1], [emb2])[0][0]
            return max(0.0, min(1.0, similarity))
            
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.5

# To use HuggingFace instead of OpenAI:
# 1. Install additional requirements: pip install transformers torch sentence-transformers
# 2. Replace the ComplianceAnalyzer class in compliance_analyzer.py with this implementation
# 3. Update the model initialization and methods accordingly
