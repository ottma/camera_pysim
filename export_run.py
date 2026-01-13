"""
Command-line utility for exporting runs to CSV.
"""
import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.data.history import RunHistoryManager
from src.reporting.csv import export_run_to_csv, export_comparison_to_csv
from src.reporting.clipboard import copy_csv_to_clipboard


def main():
    parser = argparse.ArgumentParser(description='Export camera analysis runs to CSV')
    parser.add_argument('run_ids', nargs='+', help='Run ID(s) to export')
    parser.add_argument('--output', '-o', help='Output file path (default: auto-generated)')
    parser.add_argument('--compare', '-c', action='store_true', help='Export as comparison (requires 2+ runs)')
    parser.add_argument('--clipboard', action='store_true', help='Copy to clipboard instead of saving file')
    parser.add_argument('--delimiter', default='\t', help='CSV delimiter (default: tab)')
    
    args = parser.parse_args()
    
    try:
        if args.compare and len(args.run_ids) >= 2:
            if args.clipboard:
                success = copy_csv_to_clipboard(run_ids=args.run_ids, delimiter=args.delimiter)
                if success:
                    print("✓ Comparison data copied to clipboard!")
                else:
                    print("✗ Failed to copy to clipboard")
            else:
                csv_path = export_comparison_to_csv(
                    args.run_ids,
                    output_path=args.output,
                    delimiter=args.delimiter
                )
                print(f"✓ Comparison exported to: {csv_path}")
        else:
            if len(args.run_ids) == 1:
                run_id = args.run_ids[0]
                if args.clipboard:
                    success = copy_csv_to_clipboard(run_id=run_id, delimiter=args.delimiter)
                    if success:
                        print("✓ Run data copied to clipboard!")
                    else:
                        print("✗ Failed to copy to clipboard")
                else:
                    csv_path = export_run_to_csv(
                        run_id,
                        output_path=args.output,
                        delimiter=args.delimiter
                    )
                    print(f"✓ Run exported to: {csv_path}")
            else:
                print("Error: For single run export, provide exactly one run_id")
                print("       For comparison, use --compare flag with 2+ run_ids")
                sys.exit(1)
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

