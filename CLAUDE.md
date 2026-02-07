# Claude Memory: Copper-Amyloid-SOD1 Project

## Project Overview

This project investigates bacterial amyloids in the gut microbiome that sequester copper and cross-seed SOD1 misfolding, contributing to Parkinson's disease neurodegeneration. It uses BV-BRC API to systematically extract data across representative bacterial genomes.

## Implementation Status: ✅ COMPLETE

### Three-Track Architecture (CURRENT APPROACH)

The project implements **three specialized tracks** for comprehensive data extraction:

#### Track 1: Bacterial Amyloids (`track1_bacterial_amyloids.py`)
- **Status**: ✅ Implemented and tested
- **Target**: Curli systems (CsgA/CsgB), biofilm proteins (TasA), phenol-soluble modulins (PSM)
- **Search Terms**: 36 gene terms + 15 functional terms
- **Focus**: Cross-seeding potential with human proteins

#### Track 2: Copper Homeostasis (`track2_copper_homeostasis.py`)  
- **Status**: ✅ Implemented and tested
- **Target**: Copper efflux (CopA, CusA), chaperones (CopZ), regulators (CueR)
- **Search Terms**: 36 gene terms + 18 functional terms
- **Focus**: Bacterial copper sequestration mechanisms

#### Track 3: SOD Systems (`track3_sod_systems.py`)
- **Status**: ✅ Implemented and tested  
- **Target**: Superoxide dismutases (SodA/B/C), catalases, peroxidases
- **Search Terms**: 30 gene terms + 20 functional terms
- **Focus**: Antioxidant defenses and metal cofactor dependencies

### Supporting Infrastructure

#### Core Files
- `shared_utilities.py` - Common functions across all tracks ✅
- `robust_api_handler.py` - BV-BRC API with timeout handling ✅
- `reps_converted.tsv` - Representative genome mappings ✅

#### Testing & Execution
- `quick_track_test.py` - Basic functionality testing ✅
- `test_all_tracks.py` - Comprehensive track testing ✅  
- `run_production_tracks.py` - Full production execution ✅

#### Documentation
- `README_COPPER_PROJECT.md` - Main project documentation ✅
- `THREE_TRACK_IMPLEMENTATION_SUMMARY.md` - Technical implementation details ✅
- `COPPER_AMYLOID_RESULTS_SUMMARY.md` - Previous integrated approach results ✅

## Key Commands

### Test Everything Quickly
```bash
cd /Users/raleigh/Desktop/FIG/Copper_SOD1
python3 quick_track_test.py
```

### Run Full Production (All Three Tracks)
```bash
python3 run_production_tracks.py
```

### Individual Track Testing
```bash
python3 track1_bacterial_amyloids.py    # Test Track 1
python3 track2_copper_homeostasis.py    # Test Track 2  
python3 track3_sod_systems.py           # Test Track 3
```

## Important Technical Details

### API Configuration
- **Base URL**: `https://www.bv-brc.org/api`
- **Rate Limiting**: 0.2-0.5 second delays between requests
- **Timeout Handling**: 30-120 second timeouts with exponential backoff
- **Batch Size**: 20 genomes per batch for efficiency

### Data Structure
- **Representative Genomes**: Uses `reps_converted.tsv` (same as Histidine/Alpha-synuclein projects)
- **Output Format**: JSON for complete results, CSV for features, binary matrices for ML
- **Compatibility**: Neural network ready, compatible with existing analysis pipeline

### Expected Scale
- **Total Search Terms**: 102 terms across three tracks
- **Expected Features**: 400-1100 features (vs 268 from previous integrated approach)
- **Genome Coverage**: 500+ representative genomes
- **Runtime**: 2-6 hours for full production run

## Previous Work (Reference)

### Integrated Approach Results (Legacy)
- **Files**: `copper_comprehensive_results_1754331209.json`, `copper_genome_role_matrix_1754331209.csv`
- **Results**: 268 features across 51 genomes with 20 target roles
- **Status**: Successful but less comprehensive than three-track approach

### Key Findings from Previous Work
- **Track 1 (Amyloids)**: 18 features - Limited but specific (CsgA curli systems found)
- **Track 2 (Copper)**: 133 features - Dominant system (CopA, CueA, CueR prevalent)  
- **Track 3 (SOD)**: 117 features - Highly prevalent (SodA, SodB, SodC widespread)

## Research Context

### Biological Hypothesis
Bacterial amyloids in gut microbiome sequester copper → Reduced copper bioavailability → SOD1 misfolding → Cross-seeding between bacterial and host amyloids → Parkinson's pathology

### Clinical Validation Path
Results prioritize targets for testing in SOCK mouse model (SOD1-overexpressing, copper-deficient mice) that develops Parkinson's-like pathology.

### Integration with Other Projects
- **Histidine Project**: Proven methodology and representative genome set
- **Alpha-synuclein Project**: Protein aggregation focus, chaperone analysis
- **Neural Network Training**: Same architecture as successful Histidine model

## Troubleshooting

### Common Issues
1. **Timeout Errors**: Handled automatically by robust API handler with retries
2. **Import Errors**: Ensure all files are in `/Users/raleigh/Desktop/FIG/Copper_SOD1/`
3. **Genome Loading**: Check `reps_converted.tsv` exists and is properly formatted
4. **API Rate Limits**: Built-in delays prevent overwhelming BV-BRC servers

### Test Status Validation
Run `python3 quick_track_test.py` - should show 4/4 tests passing

### Performance Optimization
- Set `genome_limit = 25` in `run_production_tracks.py` for testing
- Set `genome_limit = None` for full production runs
- Adjust batch sizes in `shared_utilities.py` if needed

## Next Steps for AI Assistants

1. **Execute Full Production Run**: Set `genome_limit = None` and run `python3 run_production_tracks.py`
2. **NCBI Taxonomy Validation**: Apply existing methodology from Histidine project
3. **Neural Network Training**: Use results with proven architecture from Histidine project
4. **Experimental Validation**: Prioritize genomes with multi-system integration for SOCK mouse testing

## File Organization

```
Copper_SOD1/
├── Core Implementation
│   ├── track1_bacterial_amyloids.py      # Track 1 implementation
│   ├── track2_copper_homeostasis.py      # Track 2 implementation  
│   ├── track3_sod_systems.py             # Track 3 implementation
│   ├── shared_utilities.py               # Common functions
│   └── robust_api_handler.py             # API interface
├── Execution Scripts
│   ├── run_production_tracks.py          # Main production runner
│   ├── quick_track_test.py               # Fast testing
│   └── test_all_tracks.py                # Comprehensive testing
├── Data Files
│   ├── reps_converted.tsv                # Representative genomes
│   └── copper_*_1754331209.*             # Previous results (reference)
├── Documentation
│   ├── README_COPPER_PROJECT.md          # Main documentation
│   ├── THREE_TRACK_IMPLEMENTATION_SUMMARY.md  # Technical details
│   └── CLAUDE.md                         # This file
└── Legacy Files
    ├── copper_amyloid_extractor.py       # Previous integrated approach
    └── various optimization scripts
```

**PROJECT STATUS: ✅ READY FOR PRODUCTION USE**