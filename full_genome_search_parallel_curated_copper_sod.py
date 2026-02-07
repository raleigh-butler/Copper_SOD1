
#!/usr/bin/env python3
"""
Full Genome Comprehensive Search - ALL 102 Copper-Amyloid-SOD Terms

Searches ALL representative genomes for ALL terms across 3 biological tracks:
- Track 1: Bacterial Amyloids (51 terms) - Cross-seeding potential
- Track 2: Copper Homeostasis (54 terms) - Metal sequestration
- Track 3: SOD Systems (50 terms) - Oxidative defense

Saves results in Alpha-Synuclein style with full BV-BRC metadata.
Expected runtime: 2-6 hours for complete analysis.
"""

import time
import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from shared_utilities import bvbrc_utils


def search_term_across_genomes(term, genome_ids, term_index, total_terms, batch_size=25):
    results = []
    batches = [genome_ids[i:i + batch_size] for i in range(0, len(genome_ids), batch_size)]

    print(f"🔍 Term {term_index}/{total_terms}: {term} — {len(batches)} genome batches")

    def search_batch(i, batch):
        start = i * batch_size
        end = min(start + batch_size, len(genome_ids))
        print(f"   🔄 Batch {i+1}/{len(batches)} — Genomes {start+1}-{end}")
        return bvbrc_utils.batch_search_across_genomes(
            search_terms=[term],
            genome_ids=batch,
            search_type='gene',
            track_name="Full_Genome_1_Term_Test"
        )

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(search_batch, i, batch) for i, batch in enumerate(batches)]
        for future in as_completed(futures):
            results.extend(future.result())

    return results


def save_comprehensive_results(all_results, output_filename):
    """Save results in Alpha-Synuclein format with full BV-BRC metadata"""
    all_detailed_features = []
    
    # Process all results to extract individual features
    for result in all_results:
        search_term = result.get('search_term', 'Unknown')
        success = result.get('success', False)
        
        if success and result.get('features'):
            # Extract each individual feature with full metadata
            for feature in result['features']:
                # Extract genome_id from accession if available
                accession = feature.get('accession', '')
                genome_id = accession.split('_')[0] if '_' in accession else result.get('genome_id', 'Unknown')
                
                feature_row = {
                    'search_term': search_term,
                    'genome_id': genome_id,
                    'success': 'TRUE',
                    'count': 1,  # Each row represents one feature
                    'error': '',
                    'accession': feature.get('accession', ''),
                    'patric_id': feature.get('patric_id', ''),  # Include if available
                    'product': feature.get('product', ''),
                    'start': feature.get('start', ''),
                    'end': feature.get('end', ''),
                    'strand': feature.get('strand', ''),
                    'feature_type': feature.get('feature_type', ''),
                    'gene': feature.get('gene', ''),
                    'locus_tag': feature.get('locus_tag', ''),
                    'protein_id': feature.get('protein_id', ''),
                    'function': feature.get('function', ''),
                    'subsystem': feature.get('subsystem', '')
                }
                all_detailed_features.append(feature_row)
    
    # Save to CSV with comprehensive format
    if all_detailed_features:
        with open(output_filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'search_term', 'genome_id', 'success', 'count', 'error',
                'accession', 'patric_id', 'product', 'start', 'end', 'strand', 
                'feature_type', 'gene', 'locus_tag', 'protein_id', 'function', 'subsystem'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_detailed_features)
        
        print(f"📁 Comprehensive results saved: {output_filename}")
        print(f"📊 Format: Alpha-Synuclein style with full BV-BRC metadata")
        print(f"📊 Features saved: {len(all_detailed_features)} individual features")
        return len(all_detailed_features)
    else:
        print(f"⚠️  No features found to save")
        return 0


def test_1_term_all_genomes():
    print("🚀 FULL GENOME 1-TERM DATA COLLECTION")
    print("="*60)

    print("📖 Loading ALL representative genomes...")
    start_load_time = time.time()
    genomes = bvbrc_utils.load_representative_genomes(limit=None)
    genome_ids = list(genomes.keys())
    load_time = time.time() - start_load_time

    if not genome_ids:
        print("❌ No genomes loaded")
        return

    print(f"✅ Loaded {len(genome_ids)} genomes in {load_time:.1f} seconds")
    print(f"📊 Sample genomes: {genome_ids[:3]}...")

    # COMPREHENSIVE SEARCH TERMS (All 3 Tracks - 102 total)
    
    # Track 1: Bacterial Amyloids (36 gene + 15 functional = 51 terms)
    track1_gene_terms = [
        # Primary Curli System (E. coli)
        'csgA', 'csgB', 'csgC', 'csgD', 'csgE', 'csgF', 'csgG',
        # Salmonella Curli Equivalents  
        'agfA', 'agfB', 'agfC', 'agfD',
        # Bacillus Biofilm Matrix
        'tasA', 'tapA', 'sipW', 'bslA', 'epsH',
        # Pseudomonas Functional Amyloids
        'fapA', 'fapB', 'fapC', 'fapD',
        # Staphylococcal Systems
        'psmA', 'psmB', 'psmC', 'psmD',
        # Streptomyces Systems
        'chpA', 'chpB', 'chpC', 'chpD', 'chpE', 'chpF', 'chpG', 'chpH',
        'rodA', 'rodB',
        # Other Bacterial Amyloids
        'repA', 'hfq'
    ]
    
    track1_functional_terms = [
        'curli', 'biofilm matrix protein', 'biofilm structural protein',
        'functional amyloid', 'aggregation protein', 'phenol soluble modulin',
        'chaplins', 'rodlins', 'extracellular matrix', 'secreted aggregation',
        'amyloid fiber', 'biofilm assembly', 'surface protein', 'adhesin', 'fimbrial protein'
    ]
    
    # Track 2: Copper Homeostasis (36 gene + 18 functional = 54 terms)
    track2_gene_terms = [
        # Major Copper Efflux Systems
        'copA', 'copB', 'copC', 'copD', 'copE', 'copF',  # cop operon
        'cusA', 'cusB', 'cusC', 'cusF', 'cusR', 'cusS',  # cus system
        'cueO', 'cueR', 'cueP',                          # cue system
        'ctrA', 'ctrB', 'ctrC', 'ctrD',                  # ctr transporters
        # Copper Chaperones and Binding
        'copZ', 'copY', 'copG', 'copH',                  # cop chaperones/regulators
        'cutC', 'cutE', 'cutF',                          # copper tolerance
        'scoA', 'scoB',                                  # copper chaperones
        # Additional Copper Systems
        'pcoA', 'pcoB', 'pcoC', 'pcoD', 'pcoE',         # pco operon
        'copL', 'copM', 'copN'                           # additional cop genes
    ]
    
    track2_functional_terms = [
        'copper transporter', 'copper efflux', 'copper resistance', 'copper export',
        'copper oxidase', 'copper chaperone', 'copper binding', 'copper homeostasis',
        'copper tolerance', 'cuprous oxidase', 'multicopper oxidase', 'copper sensor',
        'copper regulator', 'copper detoxification', 'heavy metal efflux', 'metal transport',
        'P-type ATPase copper', 'copper-translocating'
    ]
    
    # Track 3: SOD Systems (30 gene + 20 functional = 50 terms)  
    track3_gene_terms = [
        # Superoxide Dismutases
        'sodA', 'sodB', 'sodC', 'sodM', 'sodF',          # Main SOD enzymes
        'sod1', 'sod2', 'sod3',                          # Alternative naming
        # Catalases
        'katA', 'katB', 'katC', 'katE', 'katG', 'katN',  # Catalase variants
        'hpxO', 'hpxQ',                                  # Manganese catalases
        # Peroxidases and Related
        'ahpC', 'ahpF',                                  # Alkyl hydroperoxide reductase
        'tpx', 'bcp',                                    # Thiol peroxidases
        'prxA', 'prxB',                                  # Peroxiredoxins
        # Metal Cofactor Systems
        'mnhA', 'mnhB', 'mnhC',                          # Mn2+ transporters
        'feoA', 'feoB', 'feoC',                          # Fe2+ transporters
        'zurA', 'zurB', 'zurR'                           # Zn2+ regulation
    ]
    
    track3_functional_terms = [
        'superoxide dismutase', 'catalase', 'peroxidase', 'antioxidant',
        'oxidative stress', 'superoxide radical', 'hydrogen peroxide', 'reactive oxygen',
        'ROS detoxification', 'alkyl hydroperoxide reductase', 'thiol peroxidase',
        'peroxiredoxin', 'manganese transport', 'iron transport', 'metal cofactor',
        'oxidative defense', 'superoxide scavenging', 'catalase-peroxidase',
        'oxidative stress response', 'antioxidant enzyme'
    ]
    
    # COMBINE ALL TERMS
    all_terms = track1_gene_terms + track1_functional_terms + track2_gene_terms + track2_functional_terms + track3_gene_terms + track3_functional_terms
    total_terms = len(all_terms)
    all_raw_results = []
    
    print(f"\n🎯 COMPREHENSIVE SEARCH - ALL COPPER-AMYLOID-SOD TERMS:")
    print(f"   🧬 Track 1 (Bacterial Amyloids): {len(track1_gene_terms)} genes + {len(track1_functional_terms)} functional = {len(track1_gene_terms + track1_functional_terms)} terms")
    print(f"   🔥 Track 2 (Copper Homeostasis): {len(track2_gene_terms)} genes + {len(track2_functional_terms)} functional = {len(track2_gene_terms + track2_functional_terms)} terms")
    print(f"   ⚙️  Track 3 (SOD Systems): {len(track3_gene_terms)} genes + {len(track3_functional_terms)} functional = {len(track3_gene_terms + track3_functional_terms)} terms")
    print(f"   📊 TOTAL: {total_terms} search terms across {len(genome_ids)} genomes")
    print(f"   ⏱️  Expected runtime: 2-6 hours for comprehensive analysis")
    print(f"\n🚀 Starting comprehensive search...")
    start_time = time.time()

    for i, term in enumerate(all_terms, 1):
        term_results = search_term_across_genomes(term, genome_ids, i, total_terms)
        all_raw_results.extend(term_results)

    total_time = time.time() - start_time
    print(f"✅ Data collection complete in {total_time:.1f} seconds")

    # Save results in Alpha-Synuclein comprehensive format
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_file = f"copper_sod_comprehensive_results_{timestamp}.csv"
    feature_count = save_comprehensive_results(all_raw_results, output_file)
    
    if feature_count > 0:
        print(f"✅ SUCCESS: Clean, comprehensive data saved!")
        print(f"📊 {feature_count} individual features with full BV-BRC metadata")
        print(f"📁 Output file: {output_file}")
        print(f"🔄 Format matches Alpha-Synuclein project (easy to analyze)")
    else:
        print("⚠️ No results captured!")

    return {
        'execution_time': total_time,
        'total_results': feature_count,
        'output_file': output_file,
        'format': 'Alpha-Synuclein_comprehensive'
    }


def main():
    print("🧪 RUNNING 1-TERM NORMALIZED TEST\n")
    try:
        result = test_1_term_all_genomes()
        print(f"\n✅ COMPREHENSIVE SEARCH COMPLETE!")
        print(f"📊 Features found: {result['total_results']}")
        print(f"📁 Output file: {result['output_file']}")
        print(f"⏱️  Execution time: {result['execution_time']:.1f} seconds ({result['execution_time']/60:.1f} minutes)")
        print(f"🎯 Format: {result['format']} (Alpha-Synuclein style)")
        print(f"\n🔍 COMPREHENSIVE VS LIMITED COMPARISON:")
        print(f"   ❌ OLD: Only 5 test terms (copA, copZ, cueR, sodA, katA)")
        print(f"   ✅ NEW: ALL 102 terms across 3 biological tracks")
        print(f"   🔥 TRACKS: Bacterial amyloids + Copper homeostasis + SOD systems")
        print(f"   📈 RESULT: Complete copper-amyloid-SOD1 interaction data!")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
