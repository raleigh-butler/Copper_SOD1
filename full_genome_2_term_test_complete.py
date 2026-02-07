
#!/usr/bin/env python3
"""
Full Genome 2-Term Test - Optimized and Complete Data Capture
"""

import time
import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from shared_utilities import bvbrc_utils


def search_term_across_genomes(term, genome_ids, batch_size=25):
    """Helper function to search a term in batches of genome IDs"""
    results = []
    for i in range(0, len(genome_ids), batch_size):
        batch = genome_ids[i:i + batch_size]
        res = bvbrc_utils.batch_search_across_genomes(
            search_terms=[term],
            genome_ids=batch,
            search_type='gene',
            track_name="Full_Genome_2_Term_Test"
        )
        results.extend(res)
    return results


def test_2_terms_all_genomes():
    print("🚀 FULL GENOME 2-TERM DATA COLLECTION")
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

    test_terms = ['copA', 'sodA']
    all_raw_results = []

    print(f"\n🎯 Starting term-by-genome searches ({len(test_terms)} terms × {len(genome_ids)} genomes)")
    start_time = time.time()

    with ThreadPoolExecutor(max_workers=4) as executor:
        future_to_term = {
            executor.submit(search_term_across_genomes, term, genome_ids): term
            for term in test_terms
        }
        for future in as_completed(future_to_term):
            result_set = future.result()
            all_raw_results.extend(result_set)

    total_time = time.time() - start_time
    print(f"✅ Data collection complete in {total_time:.1f} seconds")

    # Write full data to CSV
    if all_raw_results:
        output_file = "full_results_output.csv"
        fieldnames = sorted(set().union(*(r.keys() for r in all_raw_results)))
        with open(output_file, "w", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_raw_results)

        print(f"📁 Saved complete result data to {output_file}")
        print(f"📦 Total entries: {len(all_raw_results)}")
    else:
        print("⚠️ No results captured!")

    return {
        'execution_time': total_time,
        'total_results': len(all_raw_results),
        'results': all_raw_results
    }


def main():
    print("🧪 RUNNING OPTIMIZED 2-TERM FULL DATA TEST\n")
    try:
        result = test_2_terms_all_genomes()
        print(f"\n✅ Test complete. Total results: {result['total_results']}")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
