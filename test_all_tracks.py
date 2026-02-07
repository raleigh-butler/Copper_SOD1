#!/usr/bin/env python3
"""
Test All Three Tracks
Comprehensive testing of Track 1 (Amyloids), Track 2 (Copper), Track 3 (SOD)
"""

import time
from track1_bacterial_amyloids import BacterialAmyloidsTrack
from track2_copper_homeostasis import CopperHomeostasisTrack  
from track3_sod_systems import SODSystemsTrack
from shared_utilities import bvbrc_utils

def test_individual_tracks():
    """Test each track individually with small genome set"""
    
    print("🧪 TESTING ALL THREE TRACKS INDIVIDUALLY")
    print("="*60)
    
    # Load small set of representative genomes for testing
    print("📖 Loading representative genomes for testing...")
    genomes = bvbrc_utils.load_representative_genomes(limit=15)
    genome_ids = list(genomes.keys())
    
    if not genome_ids:
        print("❌ No genomes loaded - cannot proceed with testing")
        return None
    
    print(f"✅ Loaded {len(genome_ids)} genomes for testing")
    print(f"Test genomes: {genome_ids[:5]}..." if len(genome_ids) > 5 else f"Test genomes: {genome_ids}")
    
    # Initialize all tracks
    track1 = BacterialAmyloidsTrack()
    track2 = CopperHomeostasisTrack()
    track3 = SODSystemsTrack()
    
    test_results = {}
    
    # Test Track 1: Bacterial Amyloids
    print(f"\n{'='*60}")
    print("🧬 TESTING TRACK 1: BACTERIAL AMYLOIDS")
    print(f"{'='*60}")
    try:
        start_time = time.time()
        track1_results = track1.run_complete_track(genome_ids)
        track1_time = time.time() - start_time
        
        test_results['track1'] = {
            'results': track1_results,
            'execution_time': track1_time,
            'status': 'success'
        }
        print(f"✅ Track 1 completed in {track1_time:.1f} seconds")
        
    except Exception as e:
        print(f"❌ Track 1 failed: {e}")
        test_results['track1'] = {'status': 'failed', 'error': str(e)}
    
    # Delay between tracks
    time.sleep(2)
    
    # Test Track 2: Copper Homeostasis
    print(f"\n{'='*60}")
    print("🟠 TESTING TRACK 2: COPPER HOMEOSTASIS")
    print(f"{'='*60}")
    try:
        start_time = time.time()
        track2_results = track2.run_complete_track(genome_ids)
        track2_time = time.time() - start_time
        
        test_results['track2'] = {
            'results': track2_results,
            'execution_time': track2_time,
            'status': 'success'
        }
        print(f"✅ Track 2 completed in {track2_time:.1f} seconds")
        
    except Exception as e:
        print(f"❌ Track 2 failed: {e}")
        test_results['track2'] = {'status': 'failed', 'error': str(e)}
    
    # Delay between tracks
    time.sleep(2)
    
    # Test Track 3: SOD Systems
    print(f"\n{'='*60}")
    print("🔵 TESTING TRACK 3: SOD SYSTEMS")
    print(f"{'='*60}")
    try:
        start_time = time.time()
        track3_results = track3.run_complete_track(genome_ids)
        track3_time = time.time() - start_time
        
        test_results['track3'] = {
            'results': track3_results,
            'execution_time': track3_time,
            'status': 'success'
        }
        print(f"✅ Track 3 completed in {track3_time:.1f} seconds")
        
    except Exception as e:
        print(f"❌ Track 3 failed: {e}")
        test_results['track3'] = {'status': 'failed', 'error': str(e)}
    
    return test_results, genome_ids

def analyze_test_results(test_results: dict, genome_ids: list):
    """Analyze and summarize test results from all tracks"""
    
    print(f"\n{'='*60}")
    print("📊 COMPREHENSIVE TEST ANALYSIS")
    print(f"{'='*60}")
    
    # Overall statistics
    successful_tracks = sum(1 for track in test_results.values() if track.get('status') == 'success')
    total_tracks = len(test_results)
    
    print(f"🎯 Overall Test Results:")
    print(f"   Tracks tested: {total_tracks}")
    print(f"   Successful tracks: {successful_tracks}")
    print(f"   Success rate: {(successful_tracks/total_tracks*100):.1f}%")
    print(f"   Genomes tested: {len(genome_ids)}")
    
    # Track-by-track analysis
    track_names = {'track1': 'Bacterial Amyloids', 'track2': 'Copper Homeostasis', 'track3': 'SOD Systems'}
    total_features = 0
    total_time = 0
    
    for track_id, track_name in track_names.items():
        track_data = test_results.get(track_id, {})
        
        if track_data.get('status') == 'success':
            results = track_data['results']
            exec_time = track_data['execution_time']
            features = results.get('total_features_found', 0)
            searches = results.get('total_searches', 0)
            success_rate = results.get('success_rate', 0)
            
            total_features += features
            total_time += exec_time
            
            print(f"\n🔬 {track_name}:")
            print(f"   Execution time: {exec_time:.1f} seconds")
            print(f"   Features found: {features}")
            print(f"   Searches performed: {searches}")
            print(f"   Search success rate: {success_rate:.1f}%")
            
        else:
            print(f"\n❌ {track_name}: FAILED")
            print(f"   Error: {track_data.get('error', 'Unknown error')}")
    
    print(f"\n🏆 COMBINED RESULTS:")
    print(f"   Total execution time: {total_time:.1f} seconds")
    print(f"   Total features found: {total_features}")
    print(f"   Average features per track: {total_features/successful_tracks:.1f}" if successful_tracks > 0 else "   No successful tracks")
    
    # API usage statistics
    api_stats = bvbrc_utils.get_api_stats()
    print(f"\n📡 API Usage Statistics:")
    print(f"   Total API calls: {api_stats['total_calls']}")
    print(f"   Successful calls: {api_stats['successful_calls']}")
    print(f"   Timeout errors: {api_stats['timeout_errors']}")
    print(f"   HTTP errors: {api_stats['http_errors']}")
    print(f"   Retry attempts: {api_stats['retry_attempts']}")
    
    if api_stats['total_calls'] > 0:
        api_success_rate = (api_stats['successful_calls'] / api_stats['total_calls']) * 100
        print(f"   API success rate: {api_success_rate:.1f}%")

def test_integration():
    """Test integration between tracks (genome-role matrix creation)"""
    
    print(f"\n{'='*60}")
    print("🔗 TESTING TRACK INTEGRATION")
    print(f"{'='*60}")
    
    # Run test of all tracks
    test_results, genome_ids = test_individual_tracks()
    
    if not test_results:
        print("❌ Cannot test integration - individual track tests failed")
        return
    
    # Analyze results
    analyze_test_results(test_results, genome_ids)
    
    # Test genome-role matrix creation
    successful_track_results = []
    for track_id, track_data in test_results.items():
        if track_data.get('status') == 'success':
            successful_track_results.append(track_data['results'])
    
    if successful_track_results:
        print(f"\n🧬 Testing genome-role matrix creation...")
        try:
            matrix_data = bvbrc_utils.create_genome_role_matrix(successful_track_results, genome_ids)
            
            print(f"✅ Matrix creation successful!")
            print(f"   Matrix size: {len(matrix_data['genomes'])} genomes × {len(matrix_data['roles'])} roles")
            print(f"   Total features: {matrix_data['total_features']}")
            print(f"   Tracks included: {', '.join(matrix_data['tracks_included'])}")
            
        except Exception as e:
            print(f"❌ Matrix creation failed: {e}")
    
    # Overall test conclusion
    print(f"\n{'='*60}")
    print("🎉 TEST COMPLETION SUMMARY")
    print(f"{'='*60}")
    
    successful_tracks = sum(1 for track in test_results.values() if track.get('status') == 'success')
    
    if successful_tracks == 3:
        print("✅ ALL TRACKS WORKING PERFECTLY!")
        print("🚀 Ready for full production runs")
    elif successful_tracks >= 2:
        print("⚠️  MOSTLY WORKING - Some tracks need attention")
        print("🔧 Fix failing tracks before production runs")
    else:
        print("❌ SIGNIFICANT ISSUES - Multiple tracks failing")
        print("🛠️  Debug and fix issues before proceeding")
    
    return test_results

def main():
    """Main test execution"""
    print("🧪 COMPREHENSIVE THREE-TRACK TESTING SUITE")
    print("="*80)
    print("Testing Track 1 (Amyloids) + Track 2 (Copper) + Track 3 (SOD)")
    print("="*80)
    
    # Run comprehensive test
    test_results = test_integration()
    
    print(f"\n✅ Testing complete! Check results above for any issues.")

if __name__ == "__main__":
    main()