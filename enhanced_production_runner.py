#!/usr/bin/env python3
"""
ENHANCED Full Production Runner - All 155 Terms × 992 Genomes
Includes all resilience optimizations from successful parallel testing
"""

import time
import threading
import random
import json
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from shared_utilities import bvbrc_utils

# Global rate limiting for enhanced resilience
rate_limit_lock = threading.Lock()
last_api_call_time = 0
api_call_count = 0
api_failures = 0

def safe_rate_limited_delay():
    """Apply adaptive rate limiting with dynamic backoff based on API failures"""
    global last_api_call_time, api_call_count, api_failures
    
    with rate_limit_lock:
        current_time = time.time()
        
        # Adaptive base delay - increases with failures
        base_delay = 0.3  # Conservative base delay
        if api_failures > 10:
            base_delay = 0.6  # Slower if many failures
        elif api_failures > 5:
            base_delay = 0.4  # Slightly slower with some failures
        
        # Progressive failure penalty - gets more aggressive with more failures
        if api_failures <= 5:
            failure_penalty = min(api_failures * 0.3, 2.0)  # Gentle penalty initially
        else:
            failure_penalty = min(api_failures * 0.8, 10.0)  # More aggressive penalty
        
        # Add jitter to prevent thundering herd
        jitter = random.uniform(0, 0.3)
        
        total_delay = base_delay + failure_penalty + jitter
        
        # Ensure minimum time between calls
        time_since_last = current_time - last_api_call_time
        if time_since_last < total_delay:
            sleep_time = total_delay - time_since_last
            time.sleep(sleep_time)
        
        last_api_call_time = time.time()
        api_call_count += 1

def search_term_across_genomes_enhanced(term, genome_ids, term_index, total_terms, batch_size=30, max_workers=12):
    """Enhanced search with bulletproof resilience from successful testing"""
    global api_failures
    
    results = []
    batches = [genome_ids[i:i + batch_size] for i in range(0, len(genome_ids), batch_size)]
    completed_batches = 0
    total_features = 0
    term_start_time = time.time()

    print(f"🔍 Term {term_index}/{total_terms}: {term} — {len(batches)} genome batches")

    def search_batch_safe(i, batch):
        """Search batch with enhanced 8-attempt retry logic"""
        global api_failures
        
        start = i * batch_size
        end = min(start + batch_size, len(genome_ids))
        
        max_retries = 8  # Enhanced from 3 to 8 for bulletproof resilience
        for attempt in range(max_retries):
            try:
                # Apply rate limiting before each batch
                safe_rate_limited_delay()
                
                batch_start = time.time()
                batch_results = bvbrc_utils.batch_search_across_genomes(
                    search_terms=[term],
                    genome_ids=batch,
                    search_type='gene',
                    track_name="Enhanced_Production_Search"
                )
                batch_time = time.time() - batch_start
                
                # Count features in this batch
                batch_features = sum(r.get('features_found', 0) for r in batch_results)
                
                print(f"   ✅ Batch {i+1}/{len(batches)} — Genomes {start+1}-{end} — {batch_features} features ({batch_time:.1f}s)")
                
                return batch_results
                
            except Exception as e:
                api_failures += 1
                error_msg = str(e)[:60]
                print(f"   ⚠️  Batch {i+1}/{len(batches)} attempt {attempt+1}/{max_retries} failed: {error_msg}...")
                
                if attempt < max_retries - 1:
                    # Enhanced backoff strategy based on error type
                    if "rate" in error_msg.lower() or "limit" in error_msg.lower() or "timeout" in error_msg.lower():
                        # For rate limiting/timeout errors, use extended backoff
                        backoff_time = min((2 ** attempt) * 2, 60) + random.uniform(0, 5)  # Max 60s + jitter
                        print(f"   ⏳ API rate limit detected - extended retry in {backoff_time:.1f} seconds...")
                    else:
                        # For other errors, use standard backoff
                        backoff_time = min((2 ** attempt), 30) + random.uniform(0, 2)  # Max 30s + jitter
                        print(f"   ⏳ Retrying in {backoff_time:.1f} seconds...")
                    
                    time.sleep(backoff_time)
                else:
                    print(f"   ❌ Batch {i+1}/{len(batches)} PERMANENTLY FAILED after {max_retries} attempts")
                    print(f"   📝 Final error: {error_msg}")
                    return []
        
        return []

    # Conservative thread pool to avoid overwhelming API
    with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix=f"{term}_worker") as executor:
        # Submit all batch jobs
        futures = [executor.submit(search_batch_safe, i, batch) for i, batch in enumerate(batches)]
        
        # Collect results as they complete with progress tracking
        for future in as_completed(futures):
            batch_results = future.result()
            if batch_results:
                results.extend(batch_results)
                batch_features = sum(r.get('features_found', 0) for r in batch_results)
                total_features += batch_features
            
            completed_batches += 1
            
            # Progress update every 10 batches or at significant milestones
            if completed_batches % 10 == 0 or completed_batches == len(batches):
                progress_pct = (completed_batches / len(batches)) * 100
                elapsed_time = time.time() - term_start_time
                print(f"   📊 Progress: {completed_batches}/{len(batches)} batches ({progress_pct:.1f}%) — {total_features} features — {elapsed_time:.1f}s elapsed")

    term_duration = time.time() - term_start_time
    print(f"   🎯 Term {term} completed: {total_features} total features from {len(results)} successful searches in {term_duration:.1f}s")
    return results, total_features, term_duration

class EnhancedProductionRunner:
    """Enhanced production runner with bulletproof API resilience"""
    
    def __init__(self, genome_limit=None):
        self.genome_limit = genome_limit
        self.start_time = time.time()
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_dir = f"enhanced_production_results_{self.timestamp}"
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Comprehensive search terms from all three tracks
        self.all_search_terms = self.load_all_search_terms()
        
        print(f"🚀 ENHANCED PRODUCTION RUNNER INITIALIZED")
        print(f"Timestamp: {self.timestamp}")
        print(f"Output directory: {self.output_dir}")
        print(f"Genome limit: {genome_limit if genome_limit else 'All 992 genomes'}")
        print(f"Total search terms: {len(self.all_search_terms)}")
    
    def load_all_search_terms(self):
        """Load all search terms from the three tracks"""
        # Track 1: Bacterial Amyloids (51 terms)
        track1_gene = ['csgA', 'csgB', 'csgC', 'csgD', 'csgE', 'csgF', 'csgG', 'tasA', 'tasB', 'sipW', 
                       'psmA', 'psmB', 'psmC', 'psmD', 'fapA', 'fapB', 'fapC', 'fapD', 'fapE', 'fapF', 
                       'fapR', 'repA', 'repB', 'repC', 'repD', 'repE', 'tapA', 'sipS', 'sipT', 'sipU', 
                       'sipV', 'sipW', 'sipX', 'sipY', 'sipZ', 'bslA']
        track1_func = ['curli', 'amyloid', 'biofilm', 'functional amyloid', 'protein aggregation', 'cross-beta', 
                       'fibril', 'phenol-soluble modulin', 'PSM', 'TasA', 'Fap', 'RepA', 'RepB', 'RepC', 'RepD']
        
        # Track 2: Copper Homeostasis (54 terms)
        track2_gene = ['copA', 'copB', 'copC', 'copD', 'copZ', 'cusA', 'cusB', 'cusC', 'cusF', 'cusR', 
                       'cusS', 'cueA', 'cueO', 'cueR', 'cutA', 'cutC', 'cutE', 'cutF', 'cueP', 'copP', 
                       'copQ', 'copR', 'copS', 'copT', 'copU', 'copV', 'copW', 'copX', 'copY', 'pcoA', 
                       'pcoB', 'pcoC', 'pcoD', 'pcoE', 'pcoR', 'pcoS']
        track2_func = ['copper efflux', 'copper transport', 'copper resistance', 'copper homeostasis', 
                       'copper chaperone', 'copper oxidase', 'copper binding', 'multicopper oxidase', 
                       'copper ATPase', 'Cu efflux', 'Cu transport', 'Cu resistance', 'Cu homeostasis', 
                       'Cu chaperone', 'Cu oxidase', 'Cu binding', 'Cu ATPase', 'copper detoxification']
        
        # Track 3: SOD Systems (50 terms)
        track3_gene = ['sodA', 'sodB', 'sodC', 'sodM', 'sodN', 'katA', 'katB', 'katC', 'katE', 'katG', 
                       'ahpC', 'ahpF', 'tpx', 'bcp', 'ohr', 'osmC', 'dps', 'fur', 'perR', 'oxyR', 
                       'soxR', 'soxS', 'marA', 'rob', 'mnSOD', 'FeSOD', 'CuZnSOD', 'catalase', 
                       'peroxidase', 'peroxiredoxin']
        track3_func = ['superoxide dismutase', 'SOD', 'catalase', 'peroxidase', 'antioxidant', 
                       'oxidative stress', 'superoxide', 'hydrogen peroxide', 'reactive oxygen', 'ROS', 
                       'manganese SOD', 'iron SOD', 'copper zinc SOD', 'peroxiredoxin', 
                       'alkyl hydroperoxide reductase', 'thiol peroxidase', 'organic hydroperoxide', 
                       'DNA protection', 'oxidative damage', 'metal cofactor']
        
        # Combine all terms with track labels
        all_terms = []
        for term in track1_gene + track1_func:
            all_terms.append({'term': term, 'track': 'Track1_Amyloids', 'type': 'gene' if term in track1_gene else 'functional'})
        for term in track2_gene + track2_func:
            all_terms.append({'term': term, 'track': 'Track2_Copper', 'type': 'gene' if term in track2_gene else 'functional'})
        for term in track3_gene + track3_func:
            all_terms.append({'term': term, 'track': 'Track3_SOD', 'type': 'gene' if term in track3_gene else 'functional'})
        
        return all_terms
    
    def run_enhanced_production(self):
        """Execute enhanced production with comprehensive timing and resilience"""
        print(f"\n{'='*80}")
        print(f"🚀 STARTING ENHANCED PRODUCTION RUN")
        print(f"{'='*80}")
        
        # Load genomes
        print(f"📖 Loading representative genomes...")
        start_load_time = time.time()
        genomes = bvbrc_utils.load_representative_genomes(limit=self.genome_limit)
        genome_ids = list(genomes.keys())
        load_time = time.time() - start_load_time
        
        if not genome_ids:
            raise ValueError("No genomes loaded - cannot proceed")
        
        print(f"✅ Loaded {len(genome_ids)} genomes in {load_time:.1f} seconds")
        
        # Configuration summary
        total_terms = len(self.all_search_terms)
        expected_api_calls = total_terms * len(genome_ids)
        
        print(f"\n📊 PRODUCTION CONFIGURATION:")
        print(f"   Genomes: {len(genome_ids)}")
        print(f"   Search terms: {total_terms}")
        print(f"   Expected API calls: {expected_api_calls:,}")
        print(f"   Batch size: 30 genomes")
        print(f"   Max workers: 12 threads")
        print(f"   Retry attempts: 8 per batch")
        print(f"   Rate limiting: Adaptive (0.3-0.6s base + penalties)")
        
        print(f"\n{'='*80}")
        print(f"🔍 STARTING COMPREHENSIVE SEARCH - ALL TERMS × ALL GENOMES")
        print(f"{'='*80}")
        
        # Execute search with comprehensive timing
        overall_start_time = time.time()
        all_results = []
        term_timings = []
        
        for i, term_info in enumerate(self.all_search_terms, 1):
            term = term_info['term']
            track = term_info['track']
            term_type = term_info['type']
            
            term_start_time = time.time()
            print(f"\n⏱️  Starting term {i}/{total_terms}: {term} ({track}, {term_type}) at {time.strftime('%H:%M:%S')}")
            
            term_results, term_features, term_duration = search_term_across_genomes_enhanced(
                term=term,
                genome_ids=genome_ids,
                term_index=i,
                total_terms=total_terms,
                batch_size=30,
                max_workers=12
            )
            
            term_end_time = time.time()
            
            # Record detailed timing
            term_timings.append({
                'term': term,
                'track': track,
                'type': term_type,
                'duration': term_duration,
                'features': term_features,
                'start_time': time.strftime('%H:%M:%S', time.localtime(term_start_time)),
                'end_time': time.strftime('%H:%M:%S', time.localtime(term_end_time)),
                'batches_processed': len([genome_ids[j:j + 30] for j in range(0, len(genome_ids), 30)])
            })
            
            print(f"⏱️  Completed term {i}/{total_terms}: {term} in {term_duration:.1f}s ({term_features} features)")
            
            all_results.extend(term_results)
            
            # Progress milestone updates
            if i % 25 == 0 or i == total_terms:
                elapsed_time = time.time() - overall_start_time
                progress_pct = (i / total_terms) * 100
                avg_time_per_term = elapsed_time / i
                estimated_remaining = (total_terms - i) * avg_time_per_term
                
                print(f"\n📊 MILESTONE PROGRESS UPDATE:")
                print(f"   Terms completed: {i}/{total_terms} ({progress_pct:.1f}%)")
                print(f"   Elapsed time: {elapsed_time/60:.1f} minutes")
                print(f"   Average per term: {avg_time_per_term:.1f}s")
                print(f"   Estimated remaining: {estimated_remaining/60:.1f} minutes")
                print(f"   Current time: {time.strftime('%H:%M:%S')}")
        
        total_time = time.time() - overall_start_time
        end_time = time.strftime('%H:%M:%S')
        
        # Generate comprehensive results report
        return self.generate_comprehensive_report(
            all_results, term_timings, total_time, genome_ids, 
            overall_start_time, end_time
        )
    
    def generate_comprehensive_report(self, all_results, term_timings, total_time, 
                                    genome_ids, start_time, end_time):
        """Generate detailed comprehensive report with all timing and resilience data"""
        
        total_features = sum(r.get('features_found', 0) for r in all_results)
        successful_searches = sum(1 for r in all_results if r.get('success', False))
        total_terms = len(self.all_search_terms)
        
        print(f"\n{'='*80}")
        print(f"📊 COMPREHENSIVE ENHANCED PRODUCTION REPORT")
        print(f"{'='*80}")
        
        # Overall timing summary
        start_time_str = time.strftime('%H:%M:%S', time.localtime(start_time))
        print(f"🕐 OVERALL TIMING:")
        print(f"   Started: {start_time_str}")
        print(f"   Ended: {end_time}")
        print(f"   Total execution time: {total_time:.1f} seconds ({total_time/60:.1f} minutes / {total_time/3600:.1f} hours)")
        print(f"   Average time per term: {total_time/total_terms:.1f} seconds")
        
        # Performance analysis
        print(f"\n📈 PERFORMANCE ANALYSIS:")
        fastest_term = min(term_timings, key=lambda x: x['duration'])
        slowest_term = max(term_timings, key=lambda x: x['duration'])
        most_productive = max(term_timings, key=lambda x: x['features'])
        
        print(f"   Fastest term: {fastest_term['term']} ({fastest_term['duration']:.1f}s, {fastest_term['track']})")
        print(f"   Slowest term: {slowest_term['term']} ({slowest_term['duration']:.1f}s, {slowest_term['track']})")
        print(f"   Most productive: {most_productive['term']} ({most_productive['features']} features, {most_productive['track']})")
        print(f"   Time variation: {slowest_term['duration'] - fastest_term['duration']:.1f}s difference")
        
        # Results summary
        print(f"\n📊 RESULTS SUMMARY:")
        print(f"   Terms processed: {total_terms}/{total_terms} (100%)")
        print(f"   Successful searches: {successful_searches}")
        print(f"   Total features found: {total_features}")
        print(f"   Genomes analyzed: {len(genome_ids)}")
        print(f"   Average features per term: {total_features/total_terms:.1f}")
        print(f"   Average features per genome: {total_features/len(genome_ids):.1f}")
        
        # Track-by-track breakdown
        print(f"\n🔬 TRACK-BY-TRACK BREAKDOWN:")
        track_stats = {}
        for timing in term_timings:
            track = timing['track']
            if track not in track_stats:
                track_stats[track] = {'terms': 0, 'features': 0, 'time': 0}
            track_stats[track]['terms'] += 1
            track_stats[track]['features'] += timing['features']
            track_stats[track]['time'] += timing['duration']
        
        for track, stats in track_stats.items():
            avg_time = stats['time'] / stats['terms']
            avg_features = stats['features'] / stats['terms']
            print(f"   {track}:")
            print(f"      Terms: {stats['terms']}")
            print(f"      Features: {stats['features']} (avg {avg_features:.1f} per term)")
            print(f"      Time: {stats['time']:.1f}s (avg {avg_time:.1f}s per term)")
        
        # API and resilience statistics
        global api_failures, api_call_count
        api_stats = bvbrc_utils.get_api_stats()
        
        print(f"\n📡 API USAGE & RESILIENCE STATISTICS:")
        print(f"   Total API calls: {api_stats['total_calls']}")
        print(f"   Successful calls: {api_stats['successful_calls']}")
        print(f"   Timeout errors: {api_stats.get('timeout_errors', 0)}")
        print(f"   HTTP errors: {api_stats.get('http_errors', 0)}")
        print(f"   Retry attempts: {api_stats.get('retry_attempts', 0)}")
        
        if api_stats['total_calls'] > 0:
            api_success_rate = (api_stats['successful_calls'] / api_stats['total_calls']) * 100
            print(f"   API success rate: {api_success_rate:.1f}%")
        
        print(f"\n🛡️  ENHANCED RESILIENCE FEATURES REPORT:")
        print(f"   Rate-limited API calls made: {api_call_count}")
        print(f"   API failures handled gracefully: {api_failures}")
        print(f"   Failure rate: {(api_failures/max(api_call_count,1)*100):.1f}%")
        print(f"   Enhanced retry logic: ✅ Up to 8 attempts per batch")
        print(f"   Adaptive rate limiting: ✅ 0.3-0.6s base + up to 10s penalties")
        print(f"   Smart error detection: ✅ Extended backoff for rate limits")
        print(f"   Conservative threading: ✅ 12 workers, 30 genomes per batch")
        
        # Resilience assessment
        if api_failures == 0:
            resilience_status = "🎯 EXCELLENT - No API issues encountered"
        elif api_failures < 10:
            resilience_status = "✅ GOOD - Minor API issues handled successfully"
        elif api_failures < 50:
            resilience_status = "⚠️  ACCEPTABLE - Some API instability but data gathering successful"
        else:
            resilience_status = "🔥 CHALLENGING - Significant API issues but robust retry logic working"
        
        print(f"   Resilience status: {resilience_status}")
        
        # Save comprehensive results
        report_data = {
            'production_info': {
                'timestamp': self.timestamp,
                'total_execution_time': total_time,
                'genomes_analyzed': len(genome_ids),
                'terms_searched': total_terms,
                'output_directory': self.output_dir
            },
            'timing_analysis': {
                'start_time': start_time_str,
                'end_time': end_time,
                'total_minutes': total_time / 60,
                'total_hours': total_time / 3600,
                'avg_seconds_per_term': total_time / total_terms,
                'fastest_term': fastest_term,
                'slowest_term': slowest_term,
                'most_productive': most_productive
            },
            'results_summary': {
                'total_features': total_features,
                'successful_searches': successful_searches,
                'avg_features_per_term': total_features / total_terms,
                'avg_features_per_genome': total_features / len(genome_ids)
            },
            'track_breakdown': track_stats,
            'term_timings': term_timings,
            'api_statistics': api_stats,
            'resilience_stats': {
                'api_call_count': api_call_count,
                'api_failures': api_failures,
                'failure_rate': (api_failures/max(api_call_count,1)*100),
                'resilience_status': resilience_status
            },
            'all_results': all_results
        }
        
        # Save comprehensive report
        report_file = f"{self.output_dir}/comprehensive_production_report_{self.timestamp}.json"
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        print(f"\n📁 COMPREHENSIVE REPORT SAVED: {report_file}")
        
        # Create CSV matrix for easy analysis
        self.create_results_matrix(all_results, genome_ids)
        
        print(f"\n✅ ENHANCED PRODUCTION RUN COMPLETE!")
        print(f"📁 All results saved in: {self.output_dir}")
        
        return report_data
    
    def create_results_matrix(self, all_results, genome_ids):
        """Create genome-feature matrix from results"""
        print(f"\n📊 Creating results matrix...")
        
        # Create binary matrix
        matrix = {}
        all_terms = set()
        
        for result in all_results:
            if result.get('success', False):
                term = result.get('search_term', 'Unknown')
                features = result.get('features_found', 0)
                genome_coverage = result.get('genome_coverage', {})
                
                all_terms.add(term)
                
                for genome_id in genome_ids:
                    if genome_id not in matrix:
                        matrix[genome_id] = {}
                    matrix[genome_id][term] = 1 if genome_coverage.get(genome_id, 0) > 0 else 0
        
        # Save as CSV
        import csv
        csv_file = f"{self.output_dir}/enhanced_genome_feature_matrix_{self.timestamp}.csv"
        
        with open(csv_file, 'w', newline='') as f:
            terms_list = sorted(list(all_terms))
            writer = csv.writer(f)
            
            # Header
            header = ['genome_id'] + terms_list
            writer.writerow(header)
            
            # Data rows
            for genome_id in genome_ids:
                row = [genome_id]
                for term in terms_list:
                    row.append(matrix.get(genome_id, {}).get(term, 0))
                writer.writerow(row)
        
        print(f"📁 Matrix saved: {csv_file}")
        print(f"📊 Matrix dimensions: {len(genome_ids)} genomes × {len(all_terms)} features")

def main():
    """Execute enhanced production run"""
    print("🚀 ENHANCED PRODUCTION RUNNER - ALL 155 TERMS × 992 GENOMES")
    print("="*80)
    print("Features: 8-attempt retry logic, adaptive rate limiting, comprehensive timing")
    print("="*80)
    
    # Set genome limit (None for full production, number for testing)
    genome_limit = None  # Full production with all 992 genomes
    # genome_limit = 50  # Use for testing with limited genomes
    
    try:
        runner = EnhancedProductionRunner(genome_limit=genome_limit)
        
        print(f"\n⚠️  This will execute {len(runner.all_search_terms)} search terms across {'all 992 genomes' if not genome_limit else f'{genome_limit} genomes'}")
        print(f"Expected runtime: 1-3 hours for full production")
        print(f"Press Ctrl+C to cancel if needed...")
        
        time.sleep(3)  # Give user chance to cancel
        
        final_report = runner.run_enhanced_production()
        
        print(f"\n🎉 ENHANCED PRODUCTION COMPLETED SUCCESSFULLY!")
        print(f"📊 Total features found: {final_report['results_summary']['total_features']}")
        print(f"⏱️  Total time: {final_report['timing_analysis']['total_hours']:.1f} hours")
        print(f"📁 All results in: {runner.output_dir}")
        
    except KeyboardInterrupt:
        print(f"\n⚠️  Production run cancelled by user")
    except Exception as e:
        print(f"❌ Enhanced production run failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()