#!/usr/bin/env python3
"""
Test timeout handling and retry logic
"""

from shared_utilities import api_handler

def test_api_robustness():
    """Test the robust API handling"""
    
    print("🧪 TESTING BV-BRC API TIMEOUT HANDLING")
    print("="*50)
    
    # Load a few test genomes
    genomes = api_handler.load_representative_genomes(limit=5)
    genome_ids = list(genomes.keys())
    
    if not genome_ids:
        print("❌ No genomes loaded for testing")
        return
    
    print(f"✅ Testing with {len(genome_ids)} genomes")
    
    # Test with a few search terms
    test_terms = ['csgA', 'copA', 'sodA']
    
    print(f"\n🔍 Testing {len(test_terms)} search terms...")
    
    for term in test_terms:
        print(f"\n--- Testing {term} ---")
        
        for i, genome_id in enumerate(genome_ids[:3]):  # Test first 3 genomes
            result = api_handler.search_gene_in_genome(term, genome_id)
            
            if result['success']:
                print(f"  ✅ {genome_id}: {result['count']} hits")
            else:
                print(f"  ❌ {genome_id}: {result.get('error', 'Unknown error')}")
    
    # Print API statistics
    print(f"\n📊 API Test Statistics:")
    print(f"  Total calls: {api_handler.stats['total_calls']}")
    print(f"  Successful: {api_handler.stats['successful_calls']}")  
    print(f"  Timeouts: {api_handler.stats['timeout_errors']}")
    print(f"  HTTP errors: {api_handler.stats['http_errors']}")
    print(f"  Retries: {api_handler.stats['retry_attempts']}")
    
    if api_handler.stats['total_calls'] > 0:
        success_rate = (api_handler.stats['successful_calls'] / api_handler.stats['total_calls']) * 100
        print(f"  Success rate: {success_rate:.1f}%")
    
    print("\n🎯 Timeout handling test complete!")

if __name__ == "__main__":
    test_api_robustness()