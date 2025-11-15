"""
RAG Processor Module
Handles semantic comparison between regulations and MOE using embeddings
Uses BERT-based models for semantic similarity
"""

import json
import numpy as np
import pickle
import os
from typing import Dict, List, Tuple
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re
import hashlib

try:
    from config import EMBEDDING_MODEL, COMPLIANT_THRESHOLD, PARTIAL_THRESHOLD
except ImportError:
    # Default values if config not found
    EMBEDDING_MODEL = 'bert-base-nli-mean-tokens'
    COMPLIANT_THRESHOLD = 70
    PARTIAL_THRESHOLD = 40


class RAGProcessor:
    """Processes regulations and MOE documents using RAG approach"""
    
    def __init__(self, regulations_path: str, model_name: str = None, cache_dir: str = "cache"):
        """
        Initialize RAG processor with regulations
        
        Args:
            regulations_path: Path to regulations.json file
            model_name: Name of the sentence transformer model to use
                       If None, uses EMBEDDING_MODEL from config
                       Options:
                       - 'bert-base-nli-mean-tokens' (BERT-based, recommended)
                       - 'all-mpnet-base-v2' (Best quality, slower)
                       - 'all-MiniLM-L6-v2' (Fast, good quality)
                       - 'paraphrase-multilingual-MiniLM-L12-v2' (Multilingual)
            cache_dir: Directory to cache precomputed embeddings
        """
        # Use config model if not specified
        if model_name is None:
            model_name = EMBEDDING_MODEL
        
        self.model_name = model_name
        self.regulations_path = regulations_path
        self.cache_dir = cache_dir
        
        # Create cache directory if it doesn't exist
        os.makedirs(cache_dir, exist_ok=True)
        
        print(f"Loading BERT model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        print(f"✓ BERT model loaded: {model_name}")
        
        self.regulations = self._load_regulations(regulations_path)
        self.regulation_embeddings = {}
        
        # Try to load cached embeddings, otherwise compute them
        self._load_or_compute_embeddings()
    
    def _load_regulations(self, path: str) -> List[Dict]:
        """Load regulations from JSON file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('regulations', [])
        except Exception as e:
            raise Exception(f"Error loading regulations: {str(e)}")
    
    def _get_cache_path(self) -> str:
        """Generate cache file path based on regulations file and model name"""
        # Create a hash of the regulations file content and model name
        with open(self.regulations_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()[:8]
        
        model_hash = hashlib.md5(self.model_name.encode()).hexdigest()[:8]
        cache_filename = f"embeddings_{file_hash}_{model_hash}.pkl"
        return os.path.join(self.cache_dir, cache_filename)
    
    def _load_or_compute_embeddings(self):
        """Load cached embeddings or compute them if cache doesn't exist"""
        cache_path = self._get_cache_path()
        
        # Try to load from cache
        if os.path.exists(cache_path):
            try:
                print(f"⚡ Loading cached embeddings from {cache_path}...")
                with open(cache_path, 'rb') as f:
                    self.regulation_embeddings = pickle.load(f)
                print(f"✓ Loaded {len(self.regulation_embeddings)} cached embeddings (instant!)")
                return
            except Exception as e:
                print(f"⚠️  Failed to load cache: {e}")
                print("   Will recompute embeddings...")
        
        # Cache doesn't exist or failed to load - compute embeddings
        self._precompute_regulation_embeddings()
        
        # Save to cache
        try:
            print(f"💾 Saving embeddings to cache: {cache_path}...")
            with open(cache_path, 'wb') as f:
                pickle.dump(self.regulation_embeddings, f)
            print(f"✓ Embeddings cached for future use")
        except Exception as e:
            print(f"⚠️  Failed to save cache: {e}")
    
    def _precompute_regulation_embeddings(self):
        """Precompute embeddings for all regulations using BATCH processing for speed"""
        print(f"⚡ Computing embeddings for regulations using {self.model_name}...")
        print(f"   Embedding dimension: {self.model.get_sentence_embedding_dimension()}D")
        print(f"   Using BATCH processing for maximum speed...")
        
        # Prepare all texts and IDs
        texts = []
        reg_ids = []
        reg_data = []
        
        for reg in self.regulations:
            reg_id = reg.get('code', 'unknown')
            text = f"{reg.get('title', '')} {reg.get('context', '')}"
            if text.strip():
                texts.append(text)
                reg_ids.append(reg_id)
                reg_data.append({
                    'text': text,
                    'title': reg.get('title', ''),
                    'context': reg.get('context', '')
                })
        
        print(f"   Processing {len(texts)} regulations in batches...")
        
        # Batch encode all texts at once - MUCH faster!
        embeddings = self.model.encode(
            texts,
            batch_size=32,  # Process 32 at a time
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        # Store embeddings
        for idx, (reg_id, embedding, data) in enumerate(zip(reg_ids, embeddings, reg_data)):
            self.regulation_embeddings[reg_id] = {
                'embedding': embedding,
                'text': data['text'],
                'title': data['title'],
                'context': data['context']
            }
        
        print(f"✓ Computed embeddings for {len(self.regulation_embeddings)} regulations (FAST!)")
    
    def extract_moe_sections(self, moe_text: str) -> List[Dict]:
        """
        Extract relevant sections from MOE text
        
        Args:
            moe_text: Full text of the MOE document
            
        Returns:
            List of sections with their text and embeddings
        """
        # Split by common section markers
        sections = []
        
        # Try to split by numbered sections, chapters, or paragraphs
        patterns = [
            r'\n\d+\.\d+\s+[A-Z]',  # 1.1 SECTION
            r'\nChapter\s+\d+',      # Chapter 1
            r'\nSection\s+\d+',      # Section 1
            r'\n[A-Z]{2,}\s*\n',     # ALL CAPS HEADERS
        ]
        
        # Split text into chunks (paragraphs or sections)
        chunks = []
        current_chunk = []
        
        for line in moe_text.split('\n'):
            if len(line.strip()) > 0:
                current_chunk.append(line)
                # Create chunks of reasonable size (5-10 lines)
                if len(current_chunk) >= 8:
                    chunk_text = '\n'.join(current_chunk)
                    if len(chunk_text.strip()) > 50:  # Minimum chunk size
                        chunks.append(chunk_text)
                    current_chunk = []
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = '\n'.join(current_chunk)
            if len(chunk_text.strip()) > 50:
                chunks.append(chunk_text)
        
        # Create embeddings for all chunks using BATCH processing
        print(f"📄 Extracting and embedding {len(chunks)} MOE sections (BATCH mode)...")
        
        # Batch encode all chunks at once - MUCH faster!
        embeddings = self.model.encode(
            chunks,
            batch_size=32,
            show_progress_bar=False,
            convert_to_numpy=True
        )
        
        # Create sections with embeddings
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            sections.append({
                'id': f"moe_section_{idx}",
                'text': chunk,
                'embedding': embedding
            })
            
            # Log first few sections
            if idx < 3:
                preview = chunk[:80].replace('\n', ' ') + "..." if len(chunk) > 80 else chunk.replace('\n', ' ')
                print(f"   [moe_section_{idx}] {preview} → {embedding.shape}")
        
        print(f"✓ Created embeddings for {len(sections)} MOE sections (FAST!)")
        return sections
    
    def calculate_similarity(self, reg_embedding: np.ndarray, moe_sections: List[Dict]) -> Tuple[float, str, str]:
        """
        Calculate similarity between a regulation and MOE sections using BERT embeddings
        
        Args:
            reg_embedding: BERT embedding of the regulation (768-dimensional)
            moe_sections: List of MOE sections with BERT embeddings
            
        Returns:
            Tuple of (max_similarity_score, best_matching_section, section_id)
        """
        if not moe_sections:
            print("    ⚠️  No MOE sections to compare")
            return 0.0, "", ""
        
        max_similarity = 0.0
        best_section = ""
        best_section_id = ""
        all_similarities = []
        
        print(f"    🔍 Comparing with {len(moe_sections)} MOE sections...")
        
        for idx, section in enumerate(moe_sections):
            # Calculate cosine similarity between BERT embeddings
            similarity = cosine_similarity(
                reg_embedding.reshape(1, -1),
                section['embedding'].reshape(1, -1)
            )[0][0]
            
            all_similarities.append(similarity)
            
            # Log each comparison (only top 3 for brevity)
            if idx < 3 or similarity > max_similarity:
                section_preview = section['text'][:60] + "..." if len(section['text']) > 60 else section['text']
                print(f"      [{section['id']}] Cosine Similarity: {similarity:.4f} | Preview: {section_preview}")
            
            if similarity > max_similarity:
                max_similarity = similarity
                best_section = section['text']
                best_section_id = section['id']
        
        # Summary statistics
        avg_similarity = np.mean(all_similarities)
        print(f"    📊 Similarity Stats:")
        print(f"       • Max: {max_similarity:.4f} (Best match)")
        print(f"       • Avg: {avg_similarity:.4f}")
        print(f"       • Min: {min(all_similarities):.4f}")
        print(f"    ✓ Best match: {best_section_id} with score {max_similarity:.4f}")
        
        return float(max_similarity), best_section, best_section_id
    
    def score_compliance(self, similarity: float) -> Tuple[int, str]:
        """
        Convert similarity score to compliance percentage and status
        Uses BERT-based semantic similarity with configurable thresholds
        
        Args:
            similarity: Cosine similarity score (0-1) from BERT embeddings
            
        Returns:
            Tuple of (percentage_score, status)
        """
        # Convert similarity (0-1) to percentage (0-100)
        percentage = similarity * 100
        
        # Use configurable thresholds
        if percentage >= COMPLIANT_THRESHOLD:
            status = "compliant"
        elif percentage >= PARTIAL_THRESHOLD:
            status = "partial"
        elif percentage > 0:
            status = "non-compliant"
        else:
            status = "missing"
        
        return int(percentage), status
    
    def analyze_gap(self, regulation: Dict, moe_section: str, similarity: float, score: int, status: str) -> Dict:
        """
        Generate detailed gap analysis
        
        Args:
            regulation: Regulation dictionary
            moe_section: Best matching MOE section
            similarity: Similarity score
            score: Compliance percentage
            status: Compliance status
            
        Returns:
            Dictionary with explanation and recommendation
        """
        reg_title = regulation.get('title', 'Unknown')
        reg_context = regulation.get('context', '')
        
        # Generate explanation based on status
        if status == "missing":
            explanation = f"No matching procedure found in MOE for '{reg_title}'. The MOE does not appear to address this requirement."
            recommendation = f"Add a dedicated section addressing {reg_title}. Include specific procedures, responsibilities, and documentation requirements."
        
        elif status == "non-compliant":
            explanation = f"MOE has minimal coverage of '{reg_title}' (score: {score}%). The existing content does not adequately address the regulation requirements."
            recommendation = f"Expand the MOE section to fully cover {reg_title}. Ensure all regulatory requirements are explicitly addressed with clear procedures."
        
        elif status == "partial":
            explanation = f"MOE partially addresses '{reg_title}' (score: {score}%). Some elements are covered but key requirements may be missing or unclear."
            recommendation = f"Review and enhance the MOE section for {reg_title}. Add missing details, clarify procedures, and ensure complete alignment with the regulation."
        
        else:  # compliant
            explanation = f"MOE adequately addresses '{reg_title}' (score: {score}%). The procedure appears to be well-documented and aligned with requirements."
            recommendation = "Maintain current documentation. Consider periodic review to ensure continued compliance."
        
        return {
            'explanation': explanation,
            'recommendation': recommendation,
            'matched_moe_section': moe_section[:500] if moe_section else "No match found"  # Limit length
        }
    
    def process_moe(self, moe_text: str) -> List[Dict]:
        """
        Process MOE document and compare with all regulations
        
        Args:
            moe_text: Full text of the MOE document
            
        Returns:
            List of analysis results for each regulation
        """
        print("Processing MOE document...")
        moe_sections = self.extract_moe_sections(moe_text)
        
        results = []
        
        print(f"\n{'='*80}")
        print(f"🔬 BERT SIMILARITY ANALYSIS - Analyzing {len(self.regulation_embeddings)} regulations")
        print(f"{'='*80}\n")
        
        for idx, (reg_id, reg_data) in enumerate(self.regulation_embeddings.items(), 1):
            print(f"\n📋 [{idx}/{len(self.regulation_embeddings)}] Regulation: {reg_id}")
            print(f"   Title: {reg_data['title'][:70]}...")
            
            # Find matching regulation details
            regulation = next((r for r in self.regulations if r.get('code') == reg_id), {})
            
            # Calculate similarity using BERT embeddings + cosine similarity
            print(f"   🧮 Calculating BERT-based cosine similarity...")
            similarity, best_section, section_id = self.calculate_similarity(
                reg_data['embedding'],
                moe_sections
            )
            
            # Score compliance
            score, status = self.score_compliance(similarity)
            
            # Log the results
            status_emoji = {
                'compliant': '✅',
                'partial': '⚠️',
                'non-compliant': '❌',
                'missing': '🚫'
            }
            print(f"\n   {status_emoji.get(status, '❓')} RESULT:")
            print(f"      • Raw Cosine Similarity: {similarity:.4f} (0.0 = different, 1.0 = identical)")
            print(f"      • Compliance Score: {score}%")
            print(f"      • Status: {status.upper()}")
            
            # Generate gap analysis
            gap_analysis = self.analyze_gap(
                regulation,
                best_section,
                similarity,
                score,
                status
            )
            
            # Determine severity
            if status == "missing":
                severity = "critical"
            elif status == "non-compliant":
                severity = "major"
            elif status == "partial":
                severity = "major" if score < 55 else "minor"
            else:
                severity = "none"
            
            print(f"      • Severity: {severity.upper()}")
            print(f"   {'-'*76}")
            
            result = {
                'regulation_id': reg_id,
                'regulation_title': reg_data['title'],
                'score': score,
                'similarity': round(similarity, 4),
                'status': status,
                'severity': severity,
                'explanation': gap_analysis['explanation'],
                'recommendation': gap_analysis['recommendation'],
                'matched_section': gap_analysis['matched_moe_section']
            }
            
            results.append(result)
        
        return results


if __name__ == "__main__":
    print("RAG Processor Module Ready")
