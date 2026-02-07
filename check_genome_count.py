#!/usr/bin/env python3
"""
Check actual genome count in reps_converted.tsv
"""

from robust_api_handler import RobustBVBRCHandler

def check_genome_count():
    """Check how many genomes we actually have"""
    
    print("🔍 CHECKING ACTUAL GENOME COUNT")
    print("="*50)
    
    # Test with no limit to get all genomes
    handler = RobustBVBRCHandler()
    all_genomes = handler.load_representative_genomes(limit=None)
    
    print(f"📊 Total genomes loaded: {len(all_genomes)}")
    
    # Show first 10 genome IDs
    genome_ids = list(all_genomes.keys())
    print(f"\n📋 First 10 genome IDs:")
    for i, genome_id in enumerate(genome_ids[:10], 1):
        genome_info = all_genomes[genome_id]
        print(f"   {i}. {genome_id}: {genome_info['genome_name']}")
    
    # Show last 5 genome IDs
    print(f"\n📋 Last 5 genome IDs:")
    for i, genome_id in enumerate(genome_ids[-5:], len(genome_ids)-4):
        genome_info = all_genomes[genome_id]
        print(f"   {i}. {genome_id}: {genome_info['genome_name']}")
    
    # Check for duplicates
    unique_ids = set(genome_ids)
    print(f"\n🔍 Duplicate check:")
    print(f"   Total genome IDs: {len(genome_ids)}")
    print(f"   Unique genome IDs: {len(unique_ids)}")
    print(f"   Duplicates found: {len(genome_ids) - len(unique_ids)}")
    
    # Check distribution of RepGen values
    rep100_values = set()
    rep200_values = set()
    
    for genome_info in all_genomes.values():
        rep100_values.add(genome_info.get('rep100', ''))
        rep200_values.add(genome_info.get('rep200', ''))
    
    print(f"\n📊 Representative genome statistics:")
    print(f"   Unique RepGen.100 values: {len(rep100_values)}")
    print(f"   Unique RepGen.200 values: {len(rep200_values)}")
    
    # Sample some taxonomic diversity
    print(f"\n🧬 Sample taxonomic diversity:")
    sample_genomes = genome_ids[::len(genome_ids)//10] if len(genome_ids) > 10 else genome_ids
    for genome_id in sample_genomes[:10]:
        genome_info = all_genomes[genome_id]
        print(f"   {genome_id}: {genome_info['genome_name']}")
    
    return len(all_genomes), all_genomes

def main():
    """Main check"""
    try:
        total_count, genomes = check_genome_count()
        
        print(f"\n{'='*50}")
        print(f"✅ GENOME COUNT VERIFICATION COMPLETE")
        print(f"{'='*50}")
        print(f"🎯 Final count: {total_count} representative genomes")
        
        if total_count < 1000:
            print(f"⚠️  Note: This seems like a smaller representative set")
            print(f"   This is likely a curated high-quality subset")
        else:
            print(f"✅ Large comprehensive genome set detected")
        
        # Update time estimates
        if total_count != 500:
            print(f"\n🔮 UPDATED PRODUCTION TIME ESTIMATES:")
            # Based on our 10-term test: 5.7 seconds per term with 15 genomes
            # Scale to full production: 102 terms, actual genome count
            estimated_time = (5.7 * 102 * total_count / 15) * 1.2  # 20% overhead
            estimated_hours = estimated_time / 3600
            print(f"   Estimated full run time: {estimated_time:.0f} seconds ({estimated_hours:.1f} hours)")
            print(f"   Terms to search: 102")
            print(f"   Genomes to analyze: {total_count}")
            
    except Exception as e:
        print(f"❌ Error checking genome count: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()