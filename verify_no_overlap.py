#!/usr/bin/env python3
"""
Verify no overlapping search terms between the three track programs
"""

def get_track_terms():
    """Extract all terms from each track"""
    
    # TRACK 1: Bacterial Amyloids (51 terms total)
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
    
    # TRACK 2: Copper Homeostasis (54 terms total)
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
    
    # TRACK 3: SOD Systems (50 terms total)  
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
    
    return {
        'track1': track1_gene_terms + track1_functional_terms,
        'track2': track2_gene_terms + track2_functional_terms, 
        'track3': track3_gene_terms + track3_functional_terms
    }

def verify_no_overlap():
    print("🔍 VERIFYING NO OVERLAP BETWEEN TRACK PROGRAMS")
    print("="*55)
    
    track_terms = get_track_terms()
    
    # Convert to sets for intersection analysis
    set1 = set(track_terms['track1'])
    set2 = set(track_terms['track2'])
    set3 = set(track_terms['track3'])
    
    print(f"📊 TERM COUNTS:")
    print(f"   Track 1 (Bacterial Amyloids): {len(set1)} terms")
    print(f"   Track 2 (Copper Homeostasis): {len(set2)} terms")
    print(f"   Track 3 (SOD Systems): {len(set3)} terms")
    print(f"   TOTAL: {len(set1) + len(set2) + len(set3)} terms")
    
    # Check for overlaps
    overlap_1_2 = set1.intersection(set2)
    overlap_1_3 = set1.intersection(set3)
    overlap_2_3 = set2.intersection(set3)
    overlap_all = set1.intersection(set2).intersection(set3)
    
    print(f"\\n🔍 OVERLAP ANALYSIS:")
    print(f"   Track 1 ∩ Track 2: {len(overlap_1_2)} terms")
    if overlap_1_2:
        print(f"      Terms: {sorted(list(overlap_1_2))}")
    
    print(f"   Track 1 ∩ Track 3: {len(overlap_1_3)} terms")
    if overlap_1_3:
        print(f"      Terms: {sorted(list(overlap_1_3))}")
    
    print(f"   Track 2 ∩ Track 3: {len(overlap_2_3)} terms")
    if overlap_2_3:
        print(f"      Terms: {sorted(list(overlap_2_3))}")
    
    print(f"   All three tracks: {len(overlap_all)} terms")
    if overlap_all:
        print(f"      Terms: {sorted(list(overlap_all))}")
    
    # Verification result
    total_overlaps = len(overlap_1_2) + len(overlap_1_3) + len(overlap_2_3)
    if total_overlaps == 0:
        print(f"\\n✅ VERIFICATION SUCCESSFUL:")
        print(f"   ✅ No overlapping terms between any tracks")
        print(f"   ✅ Each term will be searched exactly once")
        print(f"   ✅ Programs can be run independently") 
        print(f"   ✅ Results can be combined without duplication")
    else:
        print(f"\\n❌ VERIFICATION FAILED:")
        print(f"   ❌ Found {total_overlaps} overlapping terms")
        print(f"   ❌ Programs will duplicate searches")
        print(f"   ❌ Results may contain duplicates")
    
    # Show sample terms from each track
    print(f"\\n📝 SAMPLE TERMS FROM EACH TRACK:")
    print(f"   Track 1 samples: {sorted(list(set1))[:5]}")
    print(f"   Track 2 samples: {sorted(list(set2))[:5]}")
    print(f"   Track 3 samples: {sorted(list(set3))[:5]}")
    
    return total_overlaps == 0

if __name__ == "__main__":
    success = verify_no_overlap()
    if success:
        print(f"\\n🎯 READY TO RUN: All three track programs are properly separated!")
    else:
        print(f"\\n⚠️  NEEDS FIXING: Remove overlapping terms before running!")