#!/usr/bin/env python3
"""
Shared Utilities for Copper-Amyloid-SOD Track Analysis
Common functions with batching, timeout handling, and retry logic
"""

import requests
import json
import csv
import time
import os
import random
from collections import defaultdict
from typing import Dict, List, Set, Tuple, Optional
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime

class BVBRCUtilities:
    """Shared utilities for BV-BRC API interactions with batching and robust error handling"""
    
    def __init__(self):
        """Initialize BV-BRC utilities with session and configurations"""
        self.base_url = "https://www.bv-brc.org/api"
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        
        # Batching and rate limiting configuration
        self.batch_size = 25  # Genomes per batch (reduced for stability)
        self.rate_limit_delay = 1.0  # Base delay between requests
        self.max_retries = 3
        self.timeout = 45  # Increased timeout for batch requests
        self.last_request_time = 0
    
    def load_representative_genomes(self, limit: Optional[int] = None) -> Dict[str, Dict]:
        """Load representative genomes from reps_converted.tsv"""
        reps_file = 'reps_converted.tsv'
        representative_genomes = {}
        
        try:
            with open(reps_file, 'r') as f:
                lines = f.readlines()
                count = 0
                for line in lines[1:]:  # Skip header
                    if limit and count >= limit:
                        break
                    parts = line.strip().split('\t')
                    if len(parts) >= 4 and parts[0] and parts[1]:  # Valid data row
                        genome_id = parts[0].strip()
                        genome_name = parts[1].strip()
                        rep100 = parts[2].strip() if len(parts) > 2 else ''
                        rep200 = parts[3].strip() if len(parts) > 3 else ''
                        
                        representative_genomes[genome_id] = {
                            'genome_name': genome_name,
                            'rep100': rep100,
                            'rep200': rep200
                        }
                        count += 1
            
            print(f"✅ Loaded {len(representative_genomes)} representative genomes")
            return representative_genomes
            
        except Exception as e:
            print(f"❌ Error loading genomes: {e}")
            return {}
    
    def adaptive_rate_limit(self, attempt: int = 1):
        """Adaptive rate limiting with exponential backoff"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        # Base delay with exponential backoff for retries
        delay = self.rate_limit_delay * (2 ** (attempt - 1))
        
        # Add small random jitter to avoid thundering herd
        jitter = random.uniform(0.1, 0.3)
        total_delay = delay + jitter
        
        if time_since_last < total_delay:
            sleep_time = total_delay - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def search_gene_in_genome_batch(self, search_term: str, genome_batch: List[str], 
                                   search_type: str = 'gene') -> Dict:
        """Search for a term across a batch of genomes with retry logic
        
        Args:
            search_term: Gene name or functional term to search
            genome_batch: List of genome IDs to search (max batch_size)
            search_type: 'gene' for exact gene match, 'keyword' for functional search
            
        Returns:
            Dictionary with batch search results
        """
        if not genome_batch:
            return {"success": False, "error": "Empty genome batch", "results": []}
        
        url = f"{self.base_url}/genome_feature/"
        
        # Create batch query
        genome_query = ','.join(genome_batch)
        
        if search_type == 'gene':
            query = f'and(in(genome_id,({genome_query})),eq(gene,"{search_term}"))'
        elif search_type == 'keyword':
            query = f'and(in(genome_id,({genome_query})),keyword({search_term}))'
        else:
            return {"success": False, "error": f"Invalid search_type: {search_type}", "results": []}
        
        params = f"{query}&select(genome_id,patric_id,gene,product,start,end,strand,feature_type)&limit(200)"
        full_url = f"{url}?{params}"
        
        # Retry logic
        for attempt in range(1, self.max_retries + 1):
            try:
                self.adaptive_rate_limit(attempt)
                
                response = self.session.get(full_url, timeout=self.timeout)
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "search_term": search_term,
                        "search_type": search_type,
                        "genome_batch": genome_batch,
                        "batch_size": len(genome_batch),
                        "results": data,
                        "count": len(data),
                        "timestamp": time.time(),
                        "attempt": attempt
                    }
                
                elif response.status_code == 429:  # Rate limited
                    print(f"    ⏳ Rate limited (attempt {attempt}), backing off...")
                    time.sleep(5 * attempt)  # Longer backoff for rate limits
                    continue
                    
                else:
                    print(f"    ⚠️ HTTP {response.status_code} (attempt {attempt})")
                    if attempt < self.max_retries:
                        continue
                    else:
                        return {
                            "success": False,
                            "search_term": search_term,
                            "search_type": search_type,
                            "genome_batch": genome_batch,
                            "error": f"HTTP {response.status_code}",
                            "results": [],
                            "count": 0,
                            "timestamp": time.time(),
                            "final_attempt": attempt
                        }
                        
            except requests.exceptions.Timeout:
                print(f"    ⏰ Timeout (attempt {attempt})")
                if attempt < self.max_retries:
                    time.sleep(2 * attempt)
                    continue
                else:
                    return {
                        "success": False,
                        "search_term": search_term,
                        "search_type": search_type,
                        "genome_batch": genome_batch,
                        "error": "Timeout after retries",
                        "results": [],
                        "count": 0,
                        "timestamp": time.time(),
                        "final_attempt": attempt
                    }
                    
            except Exception as e:
                print(f"    ❌ Exception (attempt {attempt}): {e}")
                if attempt < self.max_retries:
                    time.sleep(1 * attempt)
                    continue
                else:
                    return {
                        "success": False,
                        "search_term": search_term,
                        "search_type": search_type,
                        "genome_batch": genome_batch,
                        "error": str(e),
                        "results": [],
                        "count": 0,
                        "timestamp": time.time(),
                        "final_attempt": attempt
                    }
        
        # Should never reach here, but just in case
        return {
            "success": False,
            "search_term": search_term,
            "error": "Unexpected end of retry loop",
            "results": [],
            "count": 0
        }
    
    def batch_search_across_genomes(self, search_terms: List[str], genome_ids: List[str], 
                                  search_type: str = 'gene', track_name: str = "Unknown") -> List[Dict]:
        """Execute systematic batched search across all genomes for all terms
        
        Args:
            search_terms: List of terms to search for
            genome_ids: List of genome IDs to search in
            search_type: 'gene' or 'keyword'
            track_name: Name of track for progress reporting
            
        Returns:
            List of all batch search results
        """
        print(f"\n=== {track_name.upper()} TRACK BATCHED SEARCH ===")
        
        # Calculate total batches
        total_batches_per_term = (len(genome_ids) + self.batch_size - 1) // self.batch_size
        total_batches = len(search_terms) * total_batches_per_term
        
        print(f"🎯 {len(search_terms)} search terms")
        print(f"🧬 {len(genome_ids)} genomes in batches of {self.batch_size}")
        print(f"📊 {total_batches} total batch requests")
        
        all_results = []
        term_progress = 0
        batch_counter = 0
        
        for search_term in search_terms:
            term_progress += 1
            print(f"\n--- Term {term_progress}/{len(search_terms)}: {search_term} ({search_type}) ---")
            
            term_total_hits = 0
            
            # Process genomes in batches
            for i in range(0, len(genome_ids), self.batch_size):
                batch_counter += 1
                genome_batch = genome_ids[i:i+self.batch_size]
                batch_num = (i // self.batch_size) + 1
                
                print(f"  Batch {batch_num}/{total_batches_per_term} ({batch_counter}/{total_batches}): {len(genome_batch)} genomes...", end=" ")
                
                batch_result = self.search_gene_in_genome_batch(search_term, genome_batch, search_type)
                all_results.append(batch_result)
                
                if batch_result['success']:
                    hits = batch_result['count']
                    term_total_hits += hits
                    print(f"✓ {hits} hits")
                else:
                    print(f"✗ Error: {batch_result.get('error', 'Unknown')}")
            
            print(f"  ✅ {search_term}: {term_total_hits} total hits")
        
        # Calculate overall statistics
        successful_batches = sum(1 for r in all_results if r['success'])
        total_hits = sum(r['count'] for r in all_results if r['success'])
        
        print(f"\n✅ {track_name} Track Complete:")
        print(f"  Total batch requests: {len(all_results)}")
        print(f"  Successful batches: {successful_batches}")
        print(f"  Total features found: {total_hits}")
        
        return all_results
    
    def extract_individual_features(self, batch_results: List[Dict]) -> List[Dict]:
        """Extract individual features from batch results for detailed analysis
        
        Args:
            batch_results: List of batch search results
            
        Returns:
            List of individual feature dictionaries
        """
        individual_features = []
        
        for batch_result in batch_results:
            if batch_result['success'] and batch_result['count'] > 0:
                search_term = batch_result['search_term']
                search_type = batch_result['search_type']
                
                for feature in batch_result['results']:
                    feature_dict = {
                        'search_term': search_term,
                        'search_type': search_type,
                        'genome_id': feature.get('genome_id', ''),
                        'patric_id': feature.get('patric_id', ''),
                        'gene': feature.get('gene', ''),
                        'product': feature.get('product', ''),
                        'start': feature.get('start', ''),
                        'end': feature.get('end', ''),
                        'strand': feature.get('strand', ''),
                        'feature_type': feature.get('feature_type', '')
                    }
                    individual_features.append(feature_dict)
        
        print(f"📋 Extracted {len(individual_features)} individual features from batch results")
        return individual_features
    
    def save_track_results(self, batch_results: List[Dict], track_name: str, search_terms: List[str]) -> Tuple[str, str]:
        """Save track results in both batch and individual feature formats
        
        Returns:
            Tuple of (batch_filename, features_filename)
        """
        timestamp = int(time.time())
        
        # Save batch results
        batch_filename = f"{track_name.lower()}_batch_results_{timestamp}.json"
        
        successful_batches = sum(1 for r in batch_results if r['success'])
        total_hits = sum(r['count'] for r in batch_results if r['success'])
        
        # Get unique genomes with hits
        unique_genomes = set()
        for result in batch_results:
            if result['success'] and result['count'] > 0:
                for feature in result['results']:
                    unique_genomes.add(feature.get('genome_id', ''))
        
        batch_data = {
            'track_name': track_name,
            'batch_results': batch_results,
            'search_terms': search_terms,
            'batch_summary': {
                'timestamp': timestamp,
                'total_batches': len(batch_results),
                'successful_batches': successful_batches,
                'total_features': total_hits,
                'unique_genomes_with_hits': len(unique_genomes),
                'batch_size': self.batch_size
            }
        }
        
        with open(batch_filename, 'w') as f:
            json.dump(batch_data, f, indent=2)
        
        # Save individual features as CSV
        features_filename = f"{track_name.lower()}_features_{timestamp}.csv"
        individual_features = self.extract_individual_features(batch_results)
        
        with open(features_filename, 'w', newline='') as f:
            if individual_features:
                fieldnames = individual_features[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(individual_features)
        
        print(f"💾 {track_name} batch results: {batch_filename}")
        print(f"💾 {track_name} feature CSV: {features_filename}")
        
        return batch_filename, features_filename
    
    def create_track_visualization(self, batch_results: List[Dict], track_name: str):
        """Create visualization for track results"""
        try:
            # Calculate term frequencies from batch results
            term_counts = defaultdict(int)
            for batch_result in batch_results:
                if batch_result['success'] and batch_result['count'] > 0:
                    term_counts[batch_result['search_term']] += batch_result['count']
            
            if not term_counts:
                print(f"⚠️  No data to visualize for {track_name}")
                return
            
            # Create bar plot
            plt.figure(figsize=(15, 8))
            
            # Sort by count for better visualization
            sorted_data = sorted(term_counts.items(), key=lambda x: x[1], reverse=True)
            terms_sorted = [x[0] for x in sorted_data]
            counts_sorted = [x[1] for x in sorted_data]
            
            bars = plt.bar(range(len(terms_sorted)), counts_sorted, color='steelblue', alpha=0.7)
            
            plt.xlabel('Search Terms')
            plt.ylabel('Number of Features Found')
            plt.title(f'{track_name} Track: Feature Distribution Across Search Terms')
            plt.xticks(range(len(terms_sorted)), terms_sorted, rotation=45, ha='right')
            
            # Add value labels on bars
            for i, bar in enumerate(bars):
                height = bar.get_height()
                if height > 0:
                    plt.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                            f'{int(height)}', ha='center', va='bottom', fontsize=9)
            
            plt.tight_layout()
            
            filename = f"{track_name.lower()}_distribution.png"
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"📊 {track_name} visualization: {filename}")
            
        except Exception as e:
            print(f"⚠️  Visualization error for {track_name}: {e}")

# Global instance for easy import
bvbrc_utils = BVBRCUtilities()