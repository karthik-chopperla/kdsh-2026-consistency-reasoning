"""
Command-line interface for running the pipeline.
"""

import argparse
import sys
from pathlib import Path

from src.pipeline import create_default_pipeline


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="KDSH 2026: Long-Narrative Consistency Reasoning"
    )
    
    parser.add_argument(
        '--story-ids',
        type=str,
        nargs='+',
        help='Story IDs to process (e.g., story_001 story_002)'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Process all available stories'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default='./output',
        help='Output directory for results'
    )
    
    parser.add_argument(
        '--baseline',
        action='store_true',
        help='Use baseline reasoner (no LLM API required)'
    )
    
    parser.add_argument(
        '--reasoner',
        type=str,
        choices=['auto', 'baseline', 'openai', 'anthropic', 'ollama'],
        default='auto',
        help='Reasoner to use (default: auto)'
    )

    parser.add_argument(
        '--ollama-model',
        type=str,
        default='meta-llama/Llama-2-7b',
        help='Ollama model name to use when --reasoner=ollama'
    )
    
    parser.add_argument(
        '--no-evidence',
        action='store_true',
        help='Skip evidence extraction (faster)'
    )
    
    parser.add_argument(
        '--no-pathway',
        action='store_true',
        help='Disable Pathway usage'
    )
    
    args = parser.parse_args()
    
    # Create pipeline
    print("Initializing pipeline...")
    pipeline = create_default_pipeline(
        reasoner_choice=args.reasoner,
        use_pathway=not args.no_pathway,
        baseline=args.baseline,
        ollama_model=args.ollama_model,
    )
    
    # Determine which stories to process
    if args.all:
        story_ids = pipeline.data_loader.get_all_story_ids()
        print(f"Processing all {len(story_ids)} stories...")
    elif args.story_ids:
        story_ids = args.story_ids
        print(f"Processing {len(story_ids)} specified stories...")
    else:
        print("Error: Specify --all or provide --story-ids")
        parser.print_help()
        sys.exit(1)
    
    # Run inference
    print(f"\nRunning inference on {len(story_ids)} examples...")
    results = pipeline.run_inference(
        story_ids,
        extract_evidence=not args.no_evidence,
        output_dir=args.output_dir
    )
    
    # Save results
    csv_path = f"{args.output_dir}/results.csv"
    json_path = f"{args.output_dir}/results_detailed.json"
    
    pipeline.save_results_csv(results, csv_path)
    pipeline.save_results_json(results, json_path)
    
    # Print summary
    successes = sum(1 for r in results if r['success'])
    failures = len(results) - successes
    consistent = sum(1 for r in results if r['prediction'] == 1)
    contradicts = sum(1 for r in results if r['prediction'] == 0)
    
    print("\n" + "="*60)
    print("INFERENCE COMPLETE")
    print("="*60)
    print(f"Total processed: {len(results)}")
    print(f"Successful: {successes}")
    print(f"Failed: {failures}")
    print(f"Consistent: {consistent}")
    print(f"Contradicts: {contradicts}")
    print("="*60)


if __name__ == "__main__":
    main()
